"""Generic JSON/CSV store connector supporting any e-commerce catalog schema."""

from __future__ import annotations

import csv
import json
import pathlib
from typing import Any

from nlp_search.schema import CatalogProduct, CategoryMetadata


def _pick(row: dict[str, Any], *keys: str, default: Any = "") -> Any:
    for k in keys:
        if k in row and row[k] not in (None, ""):
            return row[k]
    return default


def load_from_dicts(
    raw_items: list[dict[str, Any]],
    raw_categories: list[dict[str, Any]] | None = None,
) -> tuple[list[CatalogProduct], list[CategoryMetadata]]:
    """Map arbitrary product dictionaries into Canonical CatalogProduct objects."""
    products: list[CatalogProduct] = []
    for idx, row in enumerate(raw_items):
        pid = str(_pick(row, "id", "product_id", "sku", "slug", default=f"item-{idx}"))
        name_ar = str(_pick(row, "name_ar", "title_ar", "arabic_name", "name", "title", default=""))
        name_en = str(_pick(row, "name_en", "title_en", "englishName", "english_name", default=""))
        raw_name = str(_pick(row, "name_raw", "name", "title", "name_ar", "name_en", default=pid))

        price = float(_pick(row, "offer_price", "offerPrice", "sale_price", "price", default=0.0) or 0.0)
        base_price = float(_pick(row, "price", "regular_price", default=price) or price)
        orig_price_raw = _pick(row, "original_price", "originalPrice", "compare_at_price", default=None)
        orig_price = float(orig_price_raw) if orig_price_raw is not None else (base_price if base_price > price else None)

        has_offer = bool(_pick(row, "is_on_offer", "has_offer", "is_flash_sale", default=False))
        disc = float(_pick(row, "discount_percent", "discount_percentage", default=0.0) or 0.0)
        if orig_price and orig_price > price and price > 0:
            has_offer = True
            if disc <= 0:
                disc = round(((orig_price - price) / orig_price) * 100.0, 2)

        tags_raw = _pick(row, "tags", "keywords", default=[])
        if isinstance(tags_raw, str):
            tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
        elif isinstance(tags_raw, list):
            tags = [str(t).strip() for t in tags_raw if t]
        else:
            tags = []

        attrs = dict(row.get("attributes") or {})
        for opt in ("sku", "code", "duration", "storage", "color", "color_ar", "color_en", "condition"):
            if row.get(opt):
                attrs[opt] = row[opt]

        img = str(_pick(row, "image_url", "imageUrl", "image", default=""))
        if not img and isinstance(row.get("images"), list) and row["images"]:
            img = str(row["images"][0])

        products.append(
            CatalogProduct(
                id=pid,
                item_type=str(_pick(row, "item_type", "type", default="product")),
                name_raw=raw_name,
                name_ar=name_ar,
                name_en=name_en,
                category_id=str(_pick(row, "category_id", "category", "category_slug", default="general")),
                category_ar=str(_pick(row, "category_ar", "category_name_ar", default="")),
                category_en=str(_pick(row, "category_en", "category_name_en", default="")),
                brand=str(_pick(row, "brand", "vendor", default="")),
                description_ar=str(_pick(row, "description_ar", "shortDescription", "description", default="")),
                description_en=str(_pick(row, "description_en", "short_description_en", default="")),
                tags=tags,
                attributes=attrs,
                price=price,
                original_price=orig_price,
                is_on_offer=has_offer,
                offer_label=str(_pick(row, "offer_label", "offerLabel", "badge", default="")),
                discount_percent=disc,
                in_stock=bool(_pick(row, "in_stock", "available", default=True)),
                stock=int(row["stock"]) if row.get("stock") is not None else None,
                rating=float(_pick(row, "rating", default=0.0) or 0.0),
                reviews_count=int(_pick(row, "reviews_count", default=0) or 0),
                is_featured=bool(_pick(row, "is_featured", "featured", default=False)),
                is_best_seller=bool(_pick(row, "is_best_seller", default=False)),
                image_url=img,
            )
        )

    categories: list[CategoryMetadata] = []
    for c in raw_categories or []:
        cid = str(_pick(c, "id", "key", "slug", default="general"))
        categories.append(
            CategoryMetadata(
                id=cid,
                name_ar=str(_pick(c, "name_ar", "name", default=cid)),
                name_en=str(_pick(c, "name_en", "englishName", default=cid)),
                description=str(_pick(c, "description", default="")),
            )
        )
    return products, categories


def load_json_or_csv(file_path: str | pathlib.Path) -> tuple[list[CatalogProduct], list[CategoryMetadata]]:
    """Load catalog from a JSON file (list or {products, categories}) or CSV file."""
    p = pathlib.Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Catalog file not found: {p}")

    if p.suffix.lower() == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            return load_from_dicts(list(reader))

    payload = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return load_from_dicts(payload)
    if isinstance(payload, dict):
        items = payload.get("products") or payload.get("items") or payload.get("services") or []
        cats = payload.get("categories") or []
        return load_from_dicts(items, cats)
    raise ValueError(f"Unsupported JSON catalog root structure in {p}")
