"""CLI management tool for Joe Store Local Bilingual NLP Search Engine."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import threading
import time
import urllib.request
import webbrowser

from connectors.joestore_connector import load_joestore_catalog
from connectors.json_csv_connector import load_json_or_csv
from nlp_search import StoreSearchEngine, StoreSearchTrainer, TrainedStoreBundle

ROOT_DIR = pathlib.Path(__file__).resolve().parent
STORES_DIR = ROOT_DIR / "stores"


def cmd_train(args: argparse.Namespace) -> None:
    if args.connector == "joestore":
        products, cats = load_joestore_catalog(args.source) if args.source else load_joestore_catalog()
    elif args.connector in ("json", "csv"):
        if not args.source:
            sys.exit("--source is required for json/csv connector")
        products, cats = load_json_or_csv(args.source)
    else:
        sys.exit(f"Unknown connector: {args.connector}")

    print(f"[Train] Loaded {len(products)} local items and {len(cats)} categories for '{args.store_id}'...")
    trainer = StoreSearchTrainer()
    bundle = trainer.train_store(
        store_id=args.store_id,
        raw_products=products,
        raw_categories=cats,
        run_classifier_cv=not args.skip_cv,
    )
    out_dir = bundle.save(STORES_DIR)
    print(f"[Train] Saved Layer 1 enriched catalog & Layer 2 trained models -> {out_dir}")
    print(json.dumps(bundle.metadata_report, ensure_ascii=False, indent=2))


def cmd_search(args: argparse.Namespace) -> None:
    bundle = TrainedStoreBundle.load(STORES_DIR, args.store_id)
    engine = StoreSearchEngine(bundle)
    res = engine.search(args.query, top_k=args.top_k, include_xray=True)
    print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))


def _open_browser_when_ready(url: str) -> None:
    health_url = f"{url}/health"
    for _ in range(60):
        try:
            with urllib.request.urlopen(health_url, timeout=1.5) as resp:
                if resp.status == 200:
                    webbrowser.open(url)
                    return
        except Exception:
            time.sleep(0.4)


def cmd_serve(args: argparse.Namespace) -> None:
    import uvicorn

    url = f"http://{args.host}:{args.port}"
    if args.open_browser:
        threading.Thread(target=_open_browser_when_ready, args=(url,), daemon=True).start()
    uvicorn.run("api.server:app", host=args.host, port=args.port, reload=args.reload)


def main() -> None:
    parser = argparse.ArgumentParser(description="Joe Store Local Bilingual NLP Search CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_train = sub.add_parser("train", help="Run Layer 1 + Layer 2 on the local Joe Store catalog")
    p_train.add_argument("--store-id", default="joe-store")
    p_train.add_argument("--connector", choices=["joestore", "json", "csv"], default="joestore")
    p_train.add_argument("--source", default=None)
    p_train.add_argument("--skip-cv", action="store_true")
    p_train.set_defaults(func=cmd_train)

    p_search = sub.add_parser("search", help="Query the trained Joe Store NLP engine")
    p_search.add_argument("--store-id", default="joe-store")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--top-k", type=int, default=8)
    p_search.set_defaults(func=cmd_search)

    p_serve = sub.add_parser("serve", help="Start FastAPI server serving Joe Store Local + LexiSearch NLP")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8000)
    p_serve.add_argument("--reload", action="store_true")
    p_serve.add_argument("--open-browser", action="store_true", help="Automatically open Joe Store UI once server is ready")
    p_serve.set_defaults(func=cmd_serve)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
