"""Connector for the self-contained local Joe Store copy inside `joe-store-local/`."""

from __future__ import annotations

import json
import pathlib
import re
from typing import Any

from nlp_search.schema import CatalogProduct, CategoryMetadata

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_JOESTORE_DIR = ROOT_DIR / "joe-store-local"


def _parse_store_categories_ts(cat_path: pathlib.Path) -> list[dict[str, Any]]:
    """Parse STORE_CATEGORIES from src/utils/categories.ts cleanly in pure Python (no Node needed)."""
    if not cat_path.exists():
        return []
    txt = cat_path.read_text(encoding="utf-8")
    m = re.search(r"export\s+const\s+STORE_CATEGORIES\b[^=]*=\s*\[(.*?)\];", txt, flags=re.DOTALL)
    if not m:
        return []
    block = m.group(1)
    # Match each object literal block `{ key: '...', name_ar: '...', name_en: '...', image: '...' }`
    cats: list[dict[str, Any]] = []
    for obj_m in re.finditer(r"\{([^{}]+)\}", block, flags=re.DOTALL):
        body = obj_m.group(1)
        fields: dict[str, str] = {}
        for field_name in ("key", "name_ar", "name_en", "image"):
            fm = re.search(rf"\b{field_name}\s*:\s*(['\"])(.*?)\1", body, flags=re.DOTALL)
            if fm:
                fields[field_name] = fm.group(2)
        if "key" in fields:
            cats.append(fields)
    return cats


def load_joestore_raw_items(
    project_dir: str | pathlib.Path = DEFAULT_JOESTORE_DIR,
    include_inactive: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load merged local frontend Product dicts + STORE_CATEGORIES without any database."""
    root = pathlib.Path(project_dir)
    seed_path = root / "src" / "data" / "seedProducts.ts"
    excel_path = root / "src" / "data" / "allExcelProducts.json"
    cat_path = root / "src" / "utils" / "categories.ts"

    seed_raw: list[dict[str, Any]] = []
    if seed_path.exists():
        txt = seed_path.read_text(encoding="utf-8")
        start = txt.find("= [")
        end = txt.rfind("];")
        if start != -1 and end != -1:
            seed_raw = json.loads(txt[start + 2 : end + 1])

    excel_raw: list[dict[str, Any]] = []
    if excel_path.exists():
        excel_raw = json.loads(excel_path.read_text(encoding="utf-8"))

    cats_raw = _parse_store_categories_ts(cat_path)

    merged: dict[str, dict[str, Any]] = {}
    for row in seed_raw + excel_raw:
        pid = str(row.get("id", "")).strip()
        if not pid or pid in merged:
            continue
        is_active = row.get("is_active", True) is not False
        if not include_inactive and not is_active:
            continue

        item = dict(row)
        price = float(item.get("price") or 0)
        orig_raw = item.get("original_price")
        orig = float(orig_raw) if orig_raw is not None else None
        stock = max(0, int(item.get("stock") or 0))
        imgs = item.get("images")
        if not isinstance(imgs, list) or not imgs:
            imgs = ["/product-placeholder.svg"]

        item["id"] = pid
        item["price"] = price
        item["stock"] = stock
        item["in_stock"] = bool(item.get("in_stock", stock > 0 and price > 0 and is_active))
        item["is_active"] = is_active
        item["images"] = imgs
        item["specs"] = item.get("specs") if isinstance(item.get("specs"), dict) else {}
        if orig and orig > price and not item.get("discount_percentage"):
            item["discount_percentage"] = round(((orig - price) / orig) * 100)
        merged[pid] = item

    return list(merged.values()), cats_raw


def load_joestore_catalog(
    project_dir: str | pathlib.Path = DEFAULT_JOESTORE_DIR,
    include_inactive: bool = False,
) -> tuple[list[CatalogProduct], list[CategoryMetadata]]:
    """Map merged local Joe Store products + categories into canonical CatalogProduct objects."""
    raw_items, cats_raw = load_joestore_raw_items(project_dir, include_inactive=include_inactive)

    categories = [
        CategoryMetadata(
            id=str(c["key"]),
            name_ar=str(c.get("name_ar", "")),
            name_en=str(c.get("name_en", "")),
        )
        for c in cats_raw
    ]
    cat_map = {c.id: c for c in categories}

    products: list[CatalogProduct] = []
    for row in raw_items:
        pid = str(row["id"])
        cid = str(row.get("category", "accessories"))
        cm = cat_map.get(cid)
        price = float(row.get("price", 0) or 0)
        orig_raw = row.get("original_price")
        orig = float(orig_raw) if orig_raw is not None else None
        disc_raw = float(row.get("discount_percentage") or 0.0)
        has_offer = bool(
            row.get("is_flash_sale")
            or disc_raw > 0
            or (orig is not None and orig > price and price > 0)
        )
        if has_offer and disc_raw <= 0 and orig and orig > price and price > 0:
            disc_raw = round(((orig - price) / orig) * 100.0, 2)

        attrs: dict[str, Any] = {
            "sku": row.get("sku", ""),
            "source_item_code": row.get("source_item_code", ""),
            "condition": row.get("condition", ""),
        }
        for k in ("storage", "color_ar", "color_en", "specs", "quick_specs", "about_item", "model_name"):
            if row.get(k):
                attrs[k] = row[k]
        if row.get("warranty_months"):
            attrs["warranty"] = f"{row['warranty_months']} شهر"

        imgs = row.get("images") or []
        products.append(
            CatalogProduct(
                id=pid,
                item_type="product",
                name_raw=str(row.get("source_name") or row.get("name_ar") or row.get("name_en") or pid),
                name_ar=str(row.get("name_ar", "")),
                name_en=str(row.get("name_en", "")),
                category_id=cid,
                category_ar=cm.name_ar if cm else "",
                category_en=cm.name_en if cm else "",
                brand=str(row.get("brand", "")),
                description_ar=str(row.get("description_ar", "")),
                description_en=str(row.get("description_en", "")),
                tags=[t for t in [row.get("brand"), cid, row.get("model_name")] if t and t != "غير محدد"],
                attributes=attrs,
                price=price,
                original_price=orig if (orig and orig > price) else None,
                is_on_offer=has_offer,
                offer_label="Flash Sale" if row.get("is_flash_sale") else ("خصم" if has_offer else ""),
                discount_percent=round(disc_raw, 2),
                in_stock=bool(row.get("in_stock", True)) and int(row.get("stock") or 0) > 0,
                stock=int(row["stock"]) if row.get("stock") is not None else None,
                rating=float(row.get("rating") or 0.0),
                reviews_count=int(row.get("reviews_count") or 0),
                is_featured=bool(row.get("is_featured", False)),
                is_best_seller=bool(row.get("is_best_seller", False)),
                image_url=str(imgs[0]) if imgs else "",
            )
        )

    return products, categories
