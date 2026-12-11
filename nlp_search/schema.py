"""Data schemas for the domain-agnostic NLP e-commerce search system."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class CatalogProduct:
    """Canonical representation of any store product/service/bundle/course."""

    id: str
    item_type: str = "product"  # e.g. 'product', 'service', 'bundle', 'course'
    name_raw: str = ""
    name_ar: str = ""
    name_en: str = ""
    category_id: str = "general"
    category_ar: str = ""
    category_en: str = ""
    brand: str = ""
    description_ar: str = ""
    description_en: str = ""
    tags: list[str] = field(default_factory=list)
    attributes: dict[str, Any] = field(default_factory=dict)
    price: float = 0.0
    original_price: float | None = None
    is_on_offer: bool = False
    offer_label: str = ""
    discount_percent: float = 0.0
    in_stock: bool = True
    stock: int | None = None
    rating: float = 0.0
    reviews_count: int = 0
    is_featured: bool = False
    is_best_seller: bool = False
    image_url: str = ""
    bilingual_aliases: list[str] = field(default_factory=list)
    enrichment_meta: dict[str, Any] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def effective_price(self) -> float:
        return float(self.price or 0.0)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CatalogProduct:
        valid = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid}
        if "id" not in filtered:
            raise ValueError("Product dictionary must contain 'id'")
        return cls(**filtered)


@dataclass
class CategoryMetadata:
    """Canonical category info supplied by a store."""

    id: str
    name_ar: str = ""
    name_en: str = ""
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ParsedIntent:
    """Structured constraints and intents extracted from user search query."""

    raw_query: str
    cleaned_query: str
    content_query: str
    want_offers: bool = False
    sort_by: str = "relevance"  # relevance | price_asc | price_desc | discount_desc | rating_desc
    min_price: float | None = None
    max_price: float | None = None
    in_stock_only: bool = False
    duration_hints: list[str] = field(default_factory=list)
    spec_tokens: list[str] = field(default_factory=list)
    numeric_tokens: list[str] = field(default_factory=list)
    intent_triggers: list[str] = field(default_factory=list)
    removed_stopwords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SpellCorrection:
    """Single token spell-correction suggestion produced by Minimum Edit Distance."""

    original: str
    corrected: str
    edit_distance: int
    similarity: float
    backtrace_ops: list[str] = field(default_factory=list)
    method: str = "med_dp"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SearchHit:
    """Single ranked search result item returned to the store frontend."""

    product: dict[str, Any]
    score: float
    score_breakdown: dict[str, float] = field(default_factory=dict)
    matched_signals: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SearchResponse:
    """Complete structured search response including X-Ray diagnostics."""

    store_id: str
    query: str
    corrected_query: str
    did_you_mean: list[SpellCorrection]
    intent: dict[str, Any]
    predicted_categories: list[dict[str, Any]]
    total_hits: int
    results: list[SearchHit]
    fallback_note: str | None = None
    xray: dict[str, Any] | None = None
    latency_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "store_id": self.store_id,
            "query": self.query,
            "corrected_query": self.corrected_query,
            "did_you_mean": [c.to_dict() for c in self.did_you_mean],
            "intent": self.intent,
            "predicted_categories": self.predicted_categories,
            "total_hits": self.total_hits,
            "results": [r.to_dict() for r in self.results],
            "fallback_note": self.fallback_note,
            "xray": self.xray,
            "latency_ms": round(self.latency_ms, 2),
        }
