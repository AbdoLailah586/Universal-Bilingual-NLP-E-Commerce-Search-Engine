"""Standalone Joe Store Local + LexiSearch NLP Server (Zero External DB)."""

from __future__ import annotations

import json
import os
import pathlib
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import APIRouter, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from connectors.joestore_connector import (
    DEFAULT_JOESTORE_DIR,
    load_joestore_catalog,
    load_joestore_raw_items,
)
from connectors.json_csv_connector import load_from_dicts, load_json_or_csv
from nlp_search import StoreSearchEngine, StoreSearchTrainer, TrainedStoreBundle

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
STORES_DIR = pathlib.Path(os.environ.get("NLP_STORES_DIR", str(ROOT_DIR / "stores")))
STORES_DIR.mkdir(parents=True, exist_ok=True)
STOREFRONT_DIR = pathlib.Path(os.environ.get("JOESTORE_LOCAL_DIR", str(DEFAULT_JOESTORE_DIR)))
DIST_DIR = STOREFRONT_DIR / "dist"
PUBLIC_DIR = STOREFRONT_DIR / "public"
DEFAULT_STORE_ID = "joe-store"

MIME_OVERRIDES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".webmanifest": "application/manifest+json; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
}

SAFE_LOCAL_SETTINGS: dict[str, Any] = {
    "store_name_ar": "جو ستور - JOE Store (نسخة البحث الذكي المحلية)",
    "store_name_en": "JOE Store (Local LexiSearch NLP Edition)",
    "meta_pixel_enabled": False,
    "meta_capi_enabled": False,
    "ga4_measurement_id": "",
    "whatsapp_automation_url": "",
    "whatsapp_automation_email": "",
    "whatsapp_automation_pass": "",
    "whatsapp_automation_token": "",
    "auto_send_on_order": False,
    "auto_send_on_status_change": False,
    "auto_alert_admin_on_order": False,
}

# Runtime caches
_ENGINES: dict[str, StoreSearchEngine] = {}
_LOCAL_PRODUCTS: list[dict[str, Any]] | None = None


def _get_local_products() -> list[dict[str, Any]]:
    global _LOCAL_PRODUCTS
    if _LOCAL_PRODUCTS is None:
        if STOREFRONT_DIR.exists():
            items, _ = load_joestore_raw_items(STOREFRONT_DIR, include_inactive=False)
            _LOCAL_PRODUCTS = items
        else:
            _LOCAL_PRODUCTS = []
    return _LOCAL_PRODUCTS


def _train_local_joestore(store_id: str = DEFAULT_STORE_ID, run_cv: bool = True) -> StoreSearchEngine:
    products, categories = load_joestore_catalog(STOREFRONT_DIR)
    trainer = StoreSearchTrainer()
    bundle = trainer.train_store(
        store_id=store_id,
        raw_products=products,
        raw_categories=categories,
        run_classifier_cv=run_cv,
    )
    bundle.save(STORES_DIR)
    engine = StoreSearchEngine(bundle)
    _ENGINES[store_id] = engine
    return engine


def _get_engine(store_id: str) -> StoreSearchEngine:
    if store_id in _ENGINES:
        return _ENGINES[store_id]
    try:
        bundle = TrainedStoreBundle.load(STORES_DIR, store_id)
        engine = StoreSearchEngine(bundle)
        _ENGINES[store_id] = engine
        return engine
    except FileNotFoundError as exc:
        if store_id == DEFAULT_STORE_ID and STOREFRONT_DIR.exists():
            return _train_local_joestore(store_id, run_cv=False)
        raise HTTPException(
            status_code=404,
            detail=f"Store '{store_id}' has not been trained yet. Call POST /stores/{store_id}/train first.",
        ) from exc


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if STOREFRONT_DIR.exists():
        _get_local_products()
        try:
            _get_engine(DEFAULT_STORE_ID)
        except Exception as exc:
            print(f"[LexiSearch Startup Warning]: {exc}")
    yield


app = FastAPI(
    title="Joe Store Local - Bilingual NLP Search Engine",
    description="Standalone local Joe Store edition powered by LexiSearch 8-Stage Bilingual NLP Engine (zero external DB).",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TrainStoreRequest(BaseModel):
    products: list[dict[str, Any]] = Field(..., description="Store product list")
    categories: list[dict[str, Any]] = Field(default_factory=list, description="Optional store category metadata")
    run_classifier_cv: bool = True


class ConnectorOnboardRequest(BaseModel):
    store_id: str = DEFAULT_STORE_ID
    connector_type: str = Field(DEFAULT_STORE_ID, description="'joestore' | 'json' | 'csv'")
    source_path: str | None = None
    run_classifier_cv: bool = True


class SearchRequest(BaseModel):
    query: str = ""
    top_k: int = 24
    category_filter: str | None = None
    include_xray: bool = True
    sort_override: str | None = None
    offers_override: bool | None = None
    max_price_override: float | None = None
    min_price_override: float | None = None


nlp_router = APIRouter()


@nlp_router.get("/health")
def nlp_health() -> dict[str, Any]:
    trained = [p.name for p in STORES_DIR.iterdir() if p.is_dir() and (p / "model_bundle.joblib").exists()]
    return {
        "status": "ok",
        "store": DEFAULT_STORE_ID,
        "mode": "local_offline",
        "loaded_stores": list(_ENGINES.keys()),
        "persisted_stores": trained,
    }


@nlp_router.get("/stores")
def list_stores() -> dict[str, Any]:
    stores = []
    for p in sorted(STORES_DIR.iterdir()):
        rpt_file = p / "training_report.json"
        if p.is_dir() and rpt_file.exists():
            rpt = json.loads(rpt_file.read_text(encoding="utf-8"))
            stores.append({
                "store_id": p.name,
                "trained_at": rpt.get("trained_at"),
                "catalog_metrics": rpt.get("catalog_metrics"),
                "dual_language_coverage_pct": rpt.get("layer1_bilingual_report", {}).get("dual_language_coverage_pct"),
            })
    return {"stores": stores}


@nlp_router.post("/stores/{store_id}/train")
def train_store(store_id: str, payload: TrainStoreRequest) -> dict[str, Any]:
    products, categories = load_from_dicts(payload.products, payload.categories)
    trainer = StoreSearchTrainer()
    bundle = trainer.train_store(
        store_id=store_id,
        raw_products=products,
        raw_categories=categories,
        run_classifier_cv=payload.run_classifier_cv,
    )
    bundle.save(STORES_DIR)
    _ENGINES[store_id] = StoreSearchEngine(bundle)
    return {
        "status": "trained",
        "store_id": store_id,
        "report": bundle.metadata_report,
    }


@nlp_router.post("/retrain")
def retrain_local_joestore() -> dict[str, Any]:
    if not STOREFRONT_DIR.exists():
        raise HTTPException(status_code=404, detail=f"Local Joe Store directory missing: {STOREFRONT_DIR}")
    engine = _train_local_joestore(DEFAULT_STORE_ID, run_cv=True)
    return {"status": "retrained", "store_id": DEFAULT_STORE_ID, "report": engine.bundle.metadata_report}


@nlp_router.post("/stores/onboard-connector")
def onboard_from_connector(req: ConnectorOnboardRequest) -> dict[str, Any]:
    ctype = req.connector_type.lower().strip()
    if ctype == "joestore":
        products, categories = load_joestore_catalog(req.source_path) if req.source_path else load_joestore_catalog()
    elif ctype in ("json", "csv"):
        if not req.source_path:
            raise HTTPException(status_code=400, detail="source_path is required for json/csv connector")
        products, categories = load_json_or_csv(req.source_path)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported connector_type: {req.connector_type}")

    trainer = StoreSearchTrainer()
    bundle = trainer.train_store(
        store_id=req.store_id,
        raw_products=products,
        raw_categories=categories,
        run_classifier_cv=req.run_classifier_cv,
    )
    bundle.save(STORES_DIR)
    _ENGINES[req.store_id] = StoreSearchEngine(bundle)
    return {"status": "trained", "store_id": req.store_id, "report": bundle.metadata_report}


@nlp_router.get("/stores/{store_id}/report")
def get_store_report(store_id: str) -> dict[str, Any]:
    engine = _get_engine(store_id)
    return engine.bundle.metadata_report


@nlp_router.get("/stores/{store_id}/search")
def search_get(
    store_id: str,
    q: str = Query("", description="User search query"),
    top_k: int = Query(24, ge=1, le=500),
    category: str | None = Query(None),
    xray: bool = Query(True),
    sort: str | None = Query(None),
    offers: bool | None = Query(None),
    max_price: float | None = Query(None),
    min_price: float | None = Query(None),
) -> dict[str, Any]:
    engine = _get_engine(store_id)
    res = engine.search(
        query=q,
        top_k=top_k,
        category_filter=category,
        include_xray=xray,
        sort_override=sort,
        offers_override=offers,
        max_price_override=max_price,
        min_price_override=min_price,
    )
    return res.to_dict()


@nlp_router.post("/stores/{store_id}/search")
def search_post(store_id: str, req: SearchRequest) -> dict[str, Any]:
    engine = _get_engine(store_id)
    res = engine.search(
        query=req.query,
        top_k=req.top_k,
        category_filter=req.category_filter,
        include_xray=req.include_xray,
        sort_override=req.sort_override,
        offers_override=req.offers_override,
        max_price_override=req.max_price_override,
        min_price_override=req.min_price_override,
    )
    return res.to_dict()


@nlp_router.get("/stores/{store_id}/suggest")
def suggest(
    store_id: str,
    q: str = Query("", description="Autocomplete prefix"),
    limit: int = Query(8, ge=1, le=20),
) -> dict[str, Any]:
    engine = _get_engine(store_id)
    return engine.suggest(q, limit=limit)


# Mount NLP API on both root paths and /api/nlp/* (used by Joe Store Local UI)
app.include_router(nlp_router)
app.include_router(nlp_router, prefix="/api/nlp")


# ---------------------------------------------------------------------------
# Local Offline Storefront API Stubs (Zero External DB, Local JSON Only)
# ---------------------------------------------------------------------------


@app.api_route("/api/health", methods=["GET", "POST"])
def api_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "database": "local-json-catalog",
        "mode": "local_offline_nlp",
        "catalog_count": len(_get_local_products()),
    }


def _slice_products(limit: int = 300, offset: int = 0) -> dict[str, Any]:
    prods = _get_local_products()
    lim = max(1, min(limit, 5000))
    off = max(0, offset)
    return {"products": prods[off : off + lim], "total": len(prods)}


@app.get("/api/store")
def api_store_get(
    method: str = Query(""),
    limit: int = Query(300),
    offset: int = Query(0),
) -> dict[str, Any]:
    if method == "getProducts":
        return {"result": _slice_products(limit=limit, offset=offset)}
    if method == "getStoreSettings":
        return {"result": SAFE_LOCAL_SETTINGS}
    return {"result": None}


@app.post("/api/store")
async def api_store_post(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    method = str(payload.get("method", ""))
    args = payload.get("args") or []

    if method == "getProducts":
        params = args[0] if args and isinstance(args[0], dict) else {}
        return JSONResponse(
            {
                "result": _slice_products(
                    limit=int(params.get("limit", 300)),
                    offset=int(params.get("offset", 0)),
                )
            }
        )
    if method == "getAllProducts":
        return JSONResponse({"result": _get_local_products()})
    if method == "getStoreSettings":
        return JSONResponse({"result": SAFE_LOCAL_SETTINGS})
    if method == "getSession":
        return JSONResponse({"result": {"success": False}})
    if method in (
        "getRecentlyViewedProductIds",
        "getProductReviews",
        "getActiveCarts",
        "getOrders",
        "getWishlistGap",
        "getCoverAdditions",
        "getScreenAdditions",
        "getAuditLog",
    ):
        return JSONResponse({"result": []})
    if method == "getCoverOverrides":
        return JSONResponse({"result": {}})
    if method == "getPersonalizedRecommendations":
        prods = _get_local_products()
        return JSONResponse({"result": {"products": prods[:12], "source": "local_featured"}})
    if method in ("trackActivity", "syncActiveCart", "logWishlistEvent", "updateStoreSettings"):
        return JSONResponse({"result": True})
    if method == "createOrder":
        ts = int(time.time())
        return JSONResponse(
            {"result": {"id": f"local-demo-{ts}", "order_number": f"LOCAL-{ts % 100000}"}}
        )
    if method in ("authenticateUser", "sendVerificationOtp", "verifyOtpAndCreateUser", "persistGoogleUser"):
        return JSONResponse(
            {
                "result": {
                    "success": False,
                    "error": "هذه النسخة المحلية تعمل بدون قاعدة بيانات أو تسجيل دخول خارجي.",
                }
            }
        )
    return JSONResponse({"result": None})


@app.post("/api/send-otp")
@app.post("/api/verify-otp")
@app.post("/api/google-auth")
def api_auth_disabled() -> dict[str, Any]:
    return {"success": False, "error": "Disabled in local offline NLP demo."}


# ---------------------------------------------------------------------------
# Static Built Storefront + Public Images + SPA Fallback (Must stay last!)
# ---------------------------------------------------------------------------


def _resolve_static_file(rel_path: str) -> pathlib.Path | None:
    clean = rel_path.lstrip("/").strip()
    if not clean:
        candidate = DIST_DIR / "index.html"
        return candidate if candidate.is_file() else None
    for base in (DIST_DIR, PUBLIC_DIR):
        if not base.exists():
            continue
        candidate = (base / clean).resolve()
        try:
            if candidate.is_relative_to(base.resolve()) and candidate.is_file():
                return candidate
        except ValueError:
            continue
    return None


@app.get("/{full_path:path}", include_in_schema=False)
def serve_joe_store_spa(full_path: str):
    if not DIST_DIR.exists():
        return JSONResponse(
            {
                "error": "joe-store-local frontend dist/ is not built yet.",
                "hint": "Run 'npm install && npm run build' inside joe-store-local/",
            },
            status_code=503,
        )

    matched = _resolve_static_file(full_path)
    if matched is not None:
        media_type = MIME_OVERRIDES.get(matched.suffix.lower())
        headers = (
            {"Cache-Control": "public, max-age=86400"}
            if "assets" in matched.parts or "product-images" in matched.parts
            else {"Cache-Control": "no-cache"}
        )
        return FileResponse(matched, media_type=media_type, headers=headers)

    index_file = DIST_DIR / "index.html"
    if not index_file.is_file():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(
        index_file,
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )
