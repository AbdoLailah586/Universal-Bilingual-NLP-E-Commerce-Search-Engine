# Joe Store Local — Bilingual NLP E-Commerce Search Engine (LexiSearch)

A **standalone, zero-database local edition of Joe Store** powered by an **8-stage Bilingual (Arabic + English) NLP Search Engine & Query Understanding Pipeline**, built from scratch using the exact algorithms taught across the NLP course lectures (`Lecs/`).

## 1-Click Run (تشغيل بضغطة زر واحدة)

Double-click **[`تشغيل_سيرفر_البحث_الذكي.bat`](تشغيل_سيرفر_البحث_الذكي.bat)** in the project root:
1. Automatically verifies/installs Python dependencies (`requirements.txt`).
2. Starts the FastAPI backend (`127.0.0.1:8000`) serving:
   - The prebuilt local Joe Store frontend (`joe-store-local/dist` + `joe-store-local/public` assets & product images).
   - Pure-Python local JSON catalog endpoints (`/api/store`, `/api/health`) with **zero external database or cloud dependencies**.
   - The trained LexiSearch NLP API (`/api/nlp/stores/joe-store/search`, `/suggest`, `/report`, `/retrain`).
3. Automatically opens **`http://127.0.0.1:8000`** in your browser once ready.

Inside the storefront:
- Toggle the **`✨ NLP`** button in the header search bar at any time to compare classic substring search vs. smart bilingual NLP search side by side.
- Click **`أشعة NLP X-Ray`** on the catalog search results page to inspect all 8 NLP stages live (Regex intent extraction, stopword removal, Minimum Edit Distance backtrace, bilingual synonym expansion, PPMI co-occurrence neighbors, SVM/NB category prediction, and hybrid score breakdown).

---

## Project Architecture

```text
NLP Project/
├── joe-store-local/              # Isolated local Joe Store React + TypeScript storefront (zero DB/secrets)
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.tsx        # ✨ NLP toggle + live typo-aware autocomplete
│   │   │   └── NlpXRayBanner.tsx # 8-stage live NLP X-Ray diagnostic drawer
│   │   ├── pages/Catalog.tsx     # Smart NLP ranking + hybrid sidebar filters
│   │   ├── services/nlpSearchClient.ts
│   │   └── data/                 # Bundled catalog snapshot (seedProducts.ts + allExcelProducts.json)
│   ├── public/                   # Local product images & icons (served directly by FastAPI)
│   └── dist/                     # Prebuilt production UI bundle for instant Python-only launch
├── nlp_search/                   # Core LexiSearch Bilingual NLP Engine (from-scratch course algorithms)
│   ├── preprocessing.py          # Arabic/English normalization, script detection, dialect stopwords
│   ├── edit_distance.py          # DP Minimum Edit Distance (ins=1, del=1, sub=2 + backtrace) & phonetic skeleton
│   ├── intent_parser.py          # Regex price/offer/stock constraints + TP/FP/FN precision-recall evaluator
│   ├── layer1_bilingual.py       # Catalog bilingual auditing, alignment learning & typo repair
│   ├── cooccurrence_lsa.py       # ±4 word-context PPMI matrix, TruncatedSVD semantic vectors & Heaps' Law
│   ├── classifier.py             # MultinomialNB, LogisticRegression & LinearSVC category ensemble
│   ├── layer2_trainer.py         # Multi-field Log TF-IDF + Char N-grams + SVD training orchestrator
│   └── engine.py                 # Hybrid relevance scorer, OOD rejection gate & X-Ray builder
├── connectors/joestore_connector.py  # Pure-Python loader for joe-store-local/ (2,957 active items)
├── api/server.py                 # FastAPI app serving NLP API + local JSON /api/store + built SPA
├── stores/joe-store/             # Pre-trained Joe Store NLP bundle + training report
├── benchmarks/                   # Ablation suite comparing Substring vs BoW vs TF-IDF vs Full Hybrid
├── tests/test_core_nlp.py        # Pytest verification suite
├── docs/                         # Technical documentation PDF
├── Lecs/                         # Course lecture PDFs (Lec 1–8)
├── manage.py                     # CLI (`train`, `search`, `serve --open-browser`)
└── تشغيل_سيرفر_البحث_الذكي.bat   # 1-click Windows launcher + auto-browser open
```

---

## Course Techniques Mapping (`Lecs/` — Lectures 1–8)

| Lecture | Course Concepts | Implemented Module |
|---|---|---|
| **Lec 1** | NLU vs NLG, Autocorrect, Information Extraction, Text Classification | `intent_parser.py`, `edit_distance.py`, `classifier.py` |
| **Lec 2** | 8-Step NLP Pipeline, Classic ML (NB / LogReg / LinearSVC), Evaluation & Deployment | `layer2_trainer.py`, `classifier.py`, `api/server.py`, `benchmarks/evaluate.py` |
| **Lec 3** | Morphological/Syntactic/Semantic/Pragmatic Phases, Heaps' Law (`\|V\| = k N^\beta`) | `preprocessing.py`, `cooccurrence_lsa.py` |
| **Lec 4** | Word/Subword/Char Tokenization, Arabic Normalization, Stopwords, **MED DP + Backtrace** | `preprocessing.py`, `edit_distance.py` |
| **Lec 5** | Unicode Regex Patterns, Constraints Extraction, Error Analysis (**TP / FP / FN, Precision & Recall**) | `intent_parser.py` |
| **Lec 6** | Distributional Hypothesis, Cosine Similarity, Dense Semantic Vectors | `cooccurrence_lsa.py`, `engine.py` |
| **Lec 7** | Sparse Representations (**BoW, Word N-Grams, Char N-Grams**) vs Dense SVD | `layer2_trainer.py`, `benchmarks/evaluate.py` |
| **Lec 8** | **Logarithmic TF-IDF** (`sublinear_tf=True`), Ranked Retrieval, **PPMI Co-occurrence Matrix** | `layer2_trainer.py`, `cooccurrence_lsa.py`, `engine.py` |

---

## Useful Developer Commands

```powershell
# Run automated unit & integration tests (8 tests)
python -m pytest tests/test_core_nlp.py -v

# Re-train the NLP model directly from joe-store-local/
python manage.py train --store-id joe-store --connector joestore

# Run benchmark comparing Substring vs BoW vs TF-IDF vs Hybrid NLP
python -m benchmarks.evaluate

# Rebuild frontend bundle after UI edits in joe-store-local/
cd joe-store-local && npm install && npm run build
```

> **Note:** The original live production Joe Store codebase and databases remain completely untouched; `joe-store-local/` is a strictly self-contained offline snapshot for local NLP research and demonstration.
