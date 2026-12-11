"""Regex-based query intent, price constraint, and attribute extraction (Lectures 1, 5)."""

from __future__ import annotations

import re
from typing import Any

from .preprocessing import CONVERSATIONAL_STOPWORDS, normalize_arabic, strip_noise_regex
from .schema import ParsedIntent

_NUM = r"(\d+(?:\.\d+)?)"
_CURRENCY = r"(?:\s*(?:جنيه(?:ا|اً|ات)?|ج\.?م\.?|جم|ج|ريال|دولار|egp|usd|sar|le))?"

RE_PRICE_BETWEEN = re.compile(
    rf"(?:^|\s)(?:من|سعر\s+من|between|from)\s+{_NUM}\s*(?:لـ?|لحد|الي|إلى|حتى|to|\-)\s*{_NUM}{_CURRENCY}(?=\s|$)",
    re.IGNORECASE,
)
RE_PRICE_MAX = re.compile(
    rf"(?:^|\s)(?:اقل\s+من|تحت|تحت\s+ال|بحد\s+اقصي|في\s+حدود|ما\s+يزيدش\s+عن|لا\s+يتجاوز|لحد|under|below|less\s+than|max|up\s+to|<)\s*{_NUM}{_CURRENCY}(?=\s|$)",
    re.IGNORECASE,
)
RE_PRICE_MIN = re.compile(
    rf"(?:^|\s)(?:اكتر\s+من|اكثر\s+من|فوق|اعلي\s+من|من\s+اول|above|over|more\s+than|min|starting\s+from|>)\s*{_NUM}{_CURRENCY}(?=\s|$)",
    re.IGNORECASE,
)

RE_OFFERS = re.compile(
    r"(?:^|\s)(عروض|عرض|الباقات|باقات\s+توفير|خصم|خصومات|تخفيض|تخفيضات|توفير|اوفر|اوفرز|سيل|flash\s*sale|offers?|deals?|discounts?|promos?|sale)(?=\s|$)",
    re.IGNORECASE,
)
RE_CHEAPEST = re.compile(
    r"(?:^|\s)(ارخص|الأرخص|الارخص|رخيص|رخيصه|اقتصادي|اقتصاديه|موفر|موفره|اقل\s+سعر|ببلاش|cheapest|cheap|budget|lowest\s+price|affordable)(?=\s|$)",
    re.IGNORECASE,
)
RE_EXPENSIVE = re.compile(
    r"(?:^|\s)(اغلي|الاغلي|أغلى|اعلي\s+سعر|غالي|فخم|فلاجشيب|expensive|highest\s+price|priciest|flagship)(?=\s|$)",
    re.IGNORECASE,
)
RE_BEST_RATED = re.compile(
    r"(?:^|\s)(افضل|احسن|اعلي\s+تقييم|ممتاز|الاكثر\s+مبيعا|الاكثر\s+طلبا|مشهور|شائع|best\s*rated|top\s*rated|highest\s*rated|best\s*seller|most\s*popular|best)(?=\s|$)",
    re.IGNORECASE,
)
RE_IN_STOCK = re.compile(
    r"(?:^|\s)(متاح|متوفر|موجود|جاهز|فوري|in\s*stock|available)(?=\s|$)",
    re.IGNORECASE,
)

RE_DURATION = re.compile(
    r"(\d+\s*(?:شهور|شهر|سنين|سنه|سنتين|ايام|يوم|months?|years?|yrs?|mos?)|شهرين|شهر\s+واحد|سنتين|سنه\s+كامله|مدي\s+الحياه|lifetime)",
    re.IGNORECASE,
)
RE_SPEC = re.compile(
    r"\b(\d+(?:\.\d+)?\s*(?:gb|tb|mb|mah|w|hz|mm|cm|m|fps|db|x)|(?:type[\s\-]?c|usb[\s\-]?c|5g|4k|8k|hd|fhd|amoled|anc|pd|qc\s*3\.?0?))\b",
    re.IGNORECASE,
)

# Normalized intent words that should not remain as noise tokens if extracted
INTENT_TRIGGER_WORDS: set[str] = {
    "عروض", "عرض", "خصم", "خصومات", "تخفيض", "تخفيضات", "توفير", "اوفر", "اوفرز", "سيل",
    "offer", "offers", "deal", "deals", "discount", "discounts", "promo", "promos", "sale",
    "ارخص", "رخيص", "رخيصه", "اقتصادي", "اقتصاديه", "موفر", "موفره", "cheapest", "cheap", "budget", "affordable",
    "اغلي", "غالي", "expensive", "flagship",
    "افضل", "احسن", "best", "متاح", "متوفر", "موجود", "available",
}


def parse_query_intent(raw_query: str) -> ParsedIntent:
    """Extract structured constraints, price filters, offers, and clean content query."""
    cleaned = strip_noise_regex(raw_query or "")
    norm = normalize_arabic(cleaned).lower()
    norm = re.sub(r"\s+", " ", norm).strip()

    work = f" {norm} "
    want_offers = False
    sort_by = "relevance"
    min_price: float | None = None
    max_price: float | None = None
    in_stock_only = False
    triggers: list[str] = []

    def _consume(pattern: re.Pattern[str], label: str) -> list[re.Match[str]]:
        nonlocal work
        matches = list(pattern.finditer(work))
        for m in matches:
            triggers.append(f"{label}:{m.group(0).strip()}")
        if matches:
            work = pattern.sub(" ", work)
        return matches

    for m in _consume(RE_PRICE_BETWEEN, "price_range"):
        lo, hi = float(m.group(1)), float(m.group(2))
        if lo > hi:
            lo, hi = hi, lo
        min_price = lo if min_price is None else max(min_price, lo)
        max_price = hi if max_price is None else min(max_price, hi)

    for m in _consume(RE_PRICE_MAX, "max_price"):
        val = float(m.group(1))
        max_price = val if max_price is None else min(max_price, val)

    for m in _consume(RE_PRICE_MIN, "min_price"):
        val = float(m.group(1))
        min_price = val if min_price is None else max(min_price, val)

    if _consume(RE_OFFERS, "offer_intent"):
        want_offers = True
        sort_by = "discount_desc"

    if _consume(RE_CHEAPEST, "sort_cheapest"):
        sort_by = "price_asc"
    elif _consume(RE_EXPENSIVE, "sort_expensive"):
        sort_by = "price_desc"
    elif _consume(RE_BEST_RATED, "sort_rating"):
        if sort_by == "relevance":
            sort_by = "rating_desc"

    if _consume(RE_IN_STOCK, "in_stock"):
        in_stock_only = True

    durations = [m.group(0).strip() for m in RE_DURATION.finditer(norm)]
    specs = [re.sub(r"\s+", "", m.group(0).lower()) for m in RE_SPEC.finditer(norm)]
    numeric_tokens = re.findall(r"\b\d+(?:\.\d+)?\b", work)

    # Strip leftover conversational stopwords cleanly for content matching
    content_tokens: list[str] = []
    removed_stopwords: list[str] = []
    for tok in work.split():
        if tok in CONVERSATIONAL_STOPWORDS:
            removed_stopwords.append(tok)
        elif tok in INTENT_TRIGGER_WORDS:
            removed_stopwords.append(tok)
        else:
            content_tokens.append(tok)

    content_query = " ".join(content_tokens).strip()
    return ParsedIntent(
        raw_query=raw_query or "",
        cleaned_query=norm,
        content_query=content_query,
        want_offers=want_offers,
        sort_by=sort_by,
        min_price=min_price,
        max_price=max_price,
        in_stock_only=in_stock_only,
        duration_hints=durations,
        spec_tokens=specs,
        numeric_tokens=numeric_tokens,
        intent_triggers=triggers,
        removed_stopwords=removed_stopwords,
    )


def evaluate_regex_extractor(labeled_cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Precision, Recall, FP, FN for intent extraction (Lecture 5 error analysis)."""
    tp = fp = fn = 0
    errors: list[dict[str, Any]] = []

    checks = ("want_offers", "sort_by", "max_price", "min_price", "in_stock_only")
    for case in labeled_cases:
        parsed = parse_query_intent(case["query"])
        expected = case["expected"]
        for field_name in checks:
            pred_val = getattr(parsed, field_name)
            exp_val = expected.get(field_name)
            # Treat default False / None / 'relevance' as negative class
            pred_pos = pred_val not in (False, None, "relevance")
            exp_pos = exp_val not in (False, None, "relevance")

            if exp_pos and pred_pos and pred_val == exp_val:
                tp += 1
            elif pred_pos and (not exp_pos or pred_val != exp_val):
                fp += 1
                errors.append({"query": case["query"], "field": field_name, "type": "FP", "pred": pred_val, "expected": exp_val})
            elif exp_pos and not pred_pos:
                fn += 1
                errors.append({"query": case["query"], "field": field_name, "type": "FN", "pred": pred_val, "expected": exp_val})

    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "errors": errors,
    }
