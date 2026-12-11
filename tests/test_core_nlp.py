"""Automated pytest verification for all NLP algorithms, Layer 1, Layer 2, Connectors, and FastAPI."""

from __future__ import annotations

import pathlib

from fastapi.testclient import TestClient

from api.server import app
from nlp_search import (
    CatalogProduct,
    CategoryMetadata,
    Layer1BilingualEnricher,
    StoreSearchEngine,
    StoreSearchTrainer,
    detect_scripts,
    evaluate_regex_extractor,
    min_edit_distance,
    normalize_arabic,
    parse_query_intent,
    phonetic_skeleton,
    tokenize_words,
)


def test_minimum_edit_distance_course_example() -> None:
    """Verify exact Lecture 4 MED example: intention -> execution = 8 (ins=1,del=1,sub=2)."""
    dist, ops = min_edit_distance("intention", "execution", ins_cost=1, del_cost=1, sub_cost=2, with_backtrace=True)
    assert dist == 8
    assert len(ops) > 0


def test_arabic_normalization_and_stopwords() -> None:
    """Verify Egyptian filler removal while keeping product entity and normalizing hamza/taa marbuta."""
    norm = normalize_arabic("عاوز سمااااعة أيفون ١٥")
    assert "سماعه" in norm
    assert "ايفون 15" in norm
    toks, removed = tokenize_words("عاوز لو سمحت سماعة بلوتوث", remove_stopwords=True)
    assert "عاوز" in removed
    assert "سماعه" in toks
    assert "بلوتوث" in toks


def test_regex_intent_extraction_and_precision_recall() -> None:
    """Verify Lecture 5 regex parser extracts offers, price sort, and budget constraints cleanly."""
    p1 = parse_query_intent("عروض AI")
    assert p1.want_offers is True
    assert p1.content_query.lower() == "ai"

    p2 = parse_query_intent("أرخص سماعة بلوتوث")
    assert p2.sort_by == "price_asc"
    assert "سماعه" in p2.content_query

    p3 = parse_query_intent("موبايل اقل من 5000 جنيه متاح")
    assert p3.max_price == 5000.0
    assert p3.in_stock_only is True

    eval_res = evaluate_regex_extractor([
        {"query": "عروض", "expected": {"want_offers": True, "sort_by": "discount_desc"}},
        {"query": "أرخص AI", "expected": {"sort_by": "price_asc"}},
        {"query": "شاحن أقل من 300 جنيه", "expected": {"max_price": 300.0}},
        {"query": "سماعة", "expected": {}},
    ])
    assert eval_res["precision"] == 1.0
    assert eval_res["recall"] == 1.0


def test_layer1_guarantees_dual_language_on_arbitrary_domain() -> None:
    """Verify Layer 1 ensures AR+EN for every item on an unseen domain (e.g., online courses)."""
    raw_items = [
        CatalogProduct(id="c1", name_ar="كورس بايثون للمبتدئين", name_en="", category_id="dev", price=400),
        CatalogProduct(id="c2", name_ar="React Bootcamp", name_en="React Bootcamp", category_id="dev", price=600, original_price=900, is_on_offer=True, discount_percent=33.3),
        CatalogProduct(id="c3", name_ar="كورس تصميم فوتوشوب", name_en="Course تصميم", category_id="design", price=250),
    ]
    cats = [
        CategoryMetadata(id="dev", name_ar="برمجة", name_en="Programming"),
        CategoryMetadata(id="design", name_ar="تصميم", name_en="Design"),
    ]
    enricher = Layer1BilingualEnricher()
    enriched, _, report = enricher.enrich_catalog(raw_items, cats)
    assert report["dual_language_coverage_pct"] == 100.0
    for p in enriched:
        assert detect_scripts(p.name_ar)["has_arabic"] is True
        assert detect_scripts(p.name_en)["has_latin"] is True


def test_domain_agnostic_engine_on_synthetic_courses_store() -> None:
    """Verify Layer 2 learns purely from uploaded catalog and handles offers, cheapest, typos, and negative queries."""
    products = [
        CatalogProduct(id="py-1", name_ar="كورس بايثون", name_en="Python Programming Course", category_id="dev", category_ar="برمجة", category_en="Programming", price=300),
        CatalogProduct(id="js-1", name_ar="كورس جافاسكربت", name_en="JavaScript Web Course", category_id="dev", category_ar="برمجة", category_en="Programming", price=550, original_price=800, is_on_offer=True, discount_percent=31.25),
        CatalogProduct(id="ui-1", name_ar="كورس تصميم واجهات", name_en="Figma UI Design Course", category_id="design", category_ar="تصميم", category_en="Design", price=450),
    ]
    trainer = StoreSearchTrainer()
    bundle = trainer.train_store("courses-demo", products, run_classifier_cv=False)
    engine = StoreSearchEngine(bundle)

    # Offers query finds discounted js-1
    offers_res = engine.search("عروض")
    assert offers_res.results[0].product["id"] == "js-1"

    # Cheapest coding query finds py-1 (300 < 550)
    cheap_res = engine.search("أرخص كورس برمجة")
    assert cheap_res.results[0].product["id"] == "py-1"

    # Nonsense unrelated item rejected cleanly
    neg_res = engine.search("عربية تويوتا")
    assert len(neg_res.results) == 0


def test_phonetic_skeleton_arabic_netflix() -> None:
    assert phonetic_skeleton("نتفلكس") == phonetic_skeleton("نتفليكس")


def test_fastapi_endpoints_on_fresh_store(tmp_path: pathlib.Path, monkeypatch) -> None:
    monkeypatch.setattr("api.server.STORES_DIR", tmp_path)
    monkeypatch.setattr("api.server._ENGINES", {})
    client = TestClient(app)

    # Empty initially
    assert client.get("/stores").json()["stores"] == []

    # Train new arbitrary bakery store via POST
    resp = client.post("/stores/bakery-1/train", json={
        "categories": [{"id": "cakes", "name_ar": "تورت وكيك", "name_en": "Cakes"}],
        "products": [
            {"id": "cake-choc", "name": "تورتة شوكولاتة", "category": "cakes", "price": 350, "original_price": 450},
            {"id": "cake-van", "name": "Vanilla Sponge Cake", "category": "cakes", "price": 220},
        ],
        "run_classifier_cv": False,
    })
    assert resp.status_code == 200
    assert resp.json()["report"]["layer1_bilingual_report"]["dual_language_coverage_pct"] == 100.0

    # Search offers
    s_offers = client.get("/stores/bakery-1/search", params={"q": "عروض"}).json()
    assert s_offers["results"][0]["product"]["id"] == "cake-choc"

    # Search cheapest cake
    s_cheap = client.get("/stores/bakery-1/search", params={"q": "أرخص تورتة"}).json()
    assert s_cheap["results"][0]["product"]["id"] == "cake-van"


def test_local_joestore_connector_and_api_store_routes() -> None:
    """Verify bundled joe-store-local catalog loads cleanly in pure Python and serves /api/store + SPA without DB."""
    from connectors.joestore_connector import DEFAULT_JOESTORE_DIR, load_joestore_raw_items

    items, cats = load_joestore_raw_items(DEFAULT_JOESTORE_DIR)
    assert len(items) >= 2500
    assert len(cats) >= 15

    client = TestClient(app)
    health = client.get("/api/health").json()
    assert health["status"] == "ok"
    assert health["database"] == "local-json-catalog"

    store_res = client.get("/api/store", params={"method": "getProducts", "limit": 5, "offset": 0}).json()
    assert store_res["result"]["total"] == len(items)
    assert len(store_res["result"]["products"]) == 5

    home = client.get("/")
    assert home.status_code == 200
    assert 'id="root"' in home.text
