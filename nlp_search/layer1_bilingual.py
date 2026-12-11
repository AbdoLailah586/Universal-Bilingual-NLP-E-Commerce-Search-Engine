"""
Layer 1: Domain-Agnostic Bilingual Product Data Preparation & Enrichment Pipeline.

Guarantees that EVERY product in ANY onboarded store has both Arabic (`name_ar`) and
English (`name_en`) representations plus cross-script phonetic aliases and repaired
catalog metadata, before Layer 2 trains the store-specific search models.
"""

from __future__ import annotations

import json
import pathlib
import re
from collections import Counter, defaultdict
from typing import Any, Protocol

from .preprocessing import (
    RE_ARABIC,
    RE_ARABIC_SPAN,
    RE_LATIN,
    RE_LATIN_SPAN,
    detect_scripts,
    normalize_arabic,
    normalize_text,
    unique_preserve_order,
)
from .schema import CatalogProduct, CategoryMetadata

DEFAULT_LEXICON_PATH = pathlib.Path(__file__).resolve().parent.parent / "resources" / "bilingual_lexicon.json"


class TranslatorBackend(Protocol):
    """Pluggable translation backend interface (offline rule-based or optional HTTP/LLM)."""

    def translate(self, text: str, source_lang: str, target_lang: str) -> str: ...


# Grapheme-to-phoneme transliteration tables (domain-agnostic phonetic bridge)
_EN_DIGRAPH_TO_AR: list[tuple[str, str]] = [
    ("chatgpt", "شات جي بي تي"),
    ("gpt", "جي بي تي"),
    ("magsafe", "ماج سيف"),
    ("bluetooth", "بلوتوث"),
    ("wireless", "وايرلس"),
    ("whatsapp", "واتساب"),
    ("youtube", "يوتيوب"),
    ("linkedin", "لينكد ان"),
    ("facebook", "فيسبوك"),
    ("instagram", "انستجرام"),
    ("tiktok", "تيك توك"),
    ("android", "اندرويد"),
    ("iphone", "ايفون"),
    ("ipad", "ايباد"),
    ("macbook", "ماك بوك"),
    ("airpods", "ايربودز"),
    ("netflix", "نتفليكس"),
    ("claude", "كلود"),
    ("gemini", "جيميناي"),
    ("grok", "جروك"),
    ("canva", "كانفا"),
    ("figma", "فيجما"),
    ("adobe", "ادوبي"),
    ("capcut", "كاب كات"),
    ("office", "اوفيس"),
    ("microsoft", "مايكروسوفت"),
    ("google", "جوجل"),
    ("apple", "ابل"),
    ("samsung", "سامسونج"),
    ("xiaomi", "شاومي"),
    ("huawei", "هواوي"),
    ("nokia", "نوكيا"),
    ("realme", "ريلمي"),
    ("infinix", "انفنكس"),
    ("oraimo", "اورايمو"),
    ("joyroom", "جوي روم"),
    ("anker", "انكر"),
    ("tion", "شن"),
    ("sion", "جن"),
    ("ight", "ايت"),
    ("eigh", "اي"),
    ("ough", "وف"),
    ("tch", "تش"),
    ("ch", "تش"),
    ("sh", "ش"),
    ("th", "ث"),
    ("ph", "ف"),
    ("kh", "خ"),
    ("gh", "غ"),
    ("qu", "كو"),
    ("ck", "ك"),
    ("oo", "و"),
    ("ee", "ي"),
    ("ea", "ي"),
    ("ou", "او"),
    ("ai", "اي"),
    ("au", "او"),
]

_EN_CHAR_TO_AR: dict[str, str] = {
    "a": "ا",
    "b": "ب",
    "c": "ك",
    "d": "د",
    "e": "ي",
    "f": "ف",
    "g": "ج",
    "h": "ه",
    "i": "ي",
    "j": "ج",
    "k": "ك",
    "l": "ل",
    "m": "م",
    "n": "ن",
    "o": "و",
    "p": "ب",
    "q": "ق",
    "r": "ر",
    "s": "س",
    "t": "ت",
    "u": "و",
    "v": "ف",
    "w": "و",
    "x": "كس",
    "y": "ي",
    "z": "ز",
}

_AR_CHAR_TO_EN: dict[str, str] = {
    "ا": "a", "أ": "a", "إ": "e", "آ": "a", "ب": "b", "ت": "t", "ث": "th",
    "ج": "g", "ح": "h", "خ": "kh", "د": "d", "ذ": "z", "ر": "r", "ز": "z",
    "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "a",
    "غ": "gh", "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n",
    "ه": "h", "ة": "a", "و": "o", "ي": "i", "ى": "a", "ؤ": "o", "ئ": "i",
    "ء": "", "پ": "p", "چ": "ch", "ڤ": "v", "گ": "g",
}


def transliterate_en_token_to_ar(token: str) -> str:
    """Compositional phonetic transliteration of an unseen English token into Arabic."""
    raw = re.sub(r"[^A-Za-z0-9]", "", token or "")
    if not raw:
        return ""
    if raw.isdigit():
        return raw

    low = raw.lower()
    # Special all-caps acronym handling (e.g. AI, USB, PD, LCD, OG, 5G) when <= 4 letters without vowels?
    if low == "ai":
        return "اي اي"
    if low == "pdf":
        return "بي دي اف"
    if low == "xai":
        return "اكس اي اي"

    # Strip trailing silent 'e' for multi-syllable words > 3 chars
    work = low[:-1] if (len(low) > 3 and low.endswith("e") and not low.endswith(("ee", "le"))) else low

    out: list[str] = []
    i = 0
    while i < len(work):
        matched = False
        for dg, ar_eq in _EN_DIGRAPH_TO_AR:
            if work.startswith(dg, i):
                out.append(ar_eq)
                i += len(dg)
                matched = True
                break
        if matched:
            continue

        ch = work[i]
        if ch.isdigit():
            out.append(ch)
        elif ch == "c" and i + 1 < len(work) and work[i + 1] in ("e", "i", "y"):
            out.append("س")
        elif ch == "e" and i == 0:
            out.append("ا")
        elif ch == "i" and i == 0:
            out.append("ا")
        elif ch == "u" and i == 0:
            out.append("ا")
        elif ch == "o" and i == 0:
            out.append("ا")
        elif ch == "a" and i > 0 and i == len(work) - 1:
            out.append("ا")
        elif ch == "e" and i > 0 and i + 1 < len(work):
            # medial short e is often omitted or subtle ي in Arabic loanwords
            if work[i - 1] not in "aeiou":
                out.append("ي")
        else:
            out.append(_EN_CHAR_TO_AR.get(ch, ""))
        i += 1

    res = "".join(out)
    return re.sub(r"\s+", " ", res).strip()


def transliterate_ar_token_to_en(token: str) -> str:
    """Phonetic transliteration of an unseen Arabic proper noun into Latin script."""
    clean = re.sub(r"[^\u0600-\u06FF0-9]", "", token or "")
    if not clean:
        return ""
    if clean.isdigit():
        return clean
    if clean.startswith("ال") and len(clean) > 3:
        return "al-" + "".join(_AR_CHAR_TO_EN.get(c, "") for c in clean[2:])
    return "".join(_AR_CHAR_TO_EN.get(c, "") for c in clean)


class BilingualLexicon:
    """Loads general linguistic mappings (`resources/bilingual_lexicon.json`)."""

    def __init__(self, lexicon_path: pathlib.Path | str = DEFAULT_LEXICON_PATH) -> None:
        path = pathlib.Path(lexicon_path)
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        self.synonym_groups: list[list[str]] = data.get("synonym_groups", [])
        self.phrase_ar_to_en: dict[str, str] = {
            normalize_arabic(k).lower(): v.lower()
            for k, v in data.get("phrase_ar_to_en", {}).items()
        }
        self.word_en_to_ar: dict[str, str] = {
            k.lower(): v for k, v in data.get("word_en_to_ar", {}).items()
        }
        self.catalog_typo_fixes: dict[str, str] = {
            k.lower(): v.lower() for k, v in data.get("catalog_typo_fixes", {}).items()
        }

        # Build fast lookup maps for bilingual term expansion
        self.token_to_group: dict[str, list[str]] = {}
        self.phrase_to_group: dict[str, list[str]] = {}
        for grp in self.synonym_groups:
            norm_grp = [normalize_text(term, strip_noise=False) for term in grp if term.strip()]
            for term in norm_grp:
                self.phrase_to_group[term] = norm_grp
                if " " not in term:
                    self.token_to_group[term] = norm_grp

        # Inverse EN -> AR from phrase_ar_to_en + word_en_to_ar
        self.en_to_ar_map: dict[str, str] = dict(self.word_en_to_ar)
        for ar_phrase, en_phrase in self.phrase_ar_to_en.items():
            if en_phrase not in self.en_to_ar_map:
                self.en_to_ar_map[en_phrase] = ar_phrase


def learn_store_bilingual_alignments(products: list[CatalogProduct]) -> tuple[dict[str, str], dict[str, str]]:
    """
    Corpus-based bilingual alignment miner (NLP alignment across already-bilingual pairs).
    Automatically learns frequent AR<->EN prefix/phrase translations from the store's own data.
    """
    ar_to_en_cooc: dict[str, Counter[str]] = defaultdict(Counter)
    en_to_ar_cooc: dict[str, Counter[str]] = defaultdict(Counter)

    for p in products:
        ar = normalize_arabic(p.name_ar or "").strip()
        en = (p.name_en or "").strip()
        if not (ar and en):
            continue
        if not (RE_ARABIC.search(ar) and RE_LATIN.search(en)):
            continue
        if normalize_text(ar) == normalize_text(en):
            continue

        # Pure-script leading segments often form exact bilingual category/type prefixes
        # e.g. "واقي شاشة غزالة" <-> "Screen protector غزالة", "سماعة أذن لاسلكية GOLD" <-> "Wireless earbuds GOLD"
        ar_prefix_m = re.match(r"^([\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+){0,3})", ar)
        en_prefix_m = re.match(r"^([A-Za-z]+(?:\s+[A-Za-z]+){0,3})", en)
        if ar_prefix_m and en_prefix_m:
            ap = normalize_arabic(ar_prefix_m.group(1)).strip()
            ep = en_prefix_m.group(1).lower().strip()
            if len(ap) >= 3 and len(ep) >= 3:
                ar_to_en_cooc[ap][ep] += 1
                en_to_ar_cooc[ep][ap] += 1

    learned_ar_en = {
        ap: cnt.most_common(1)[0][0]
        for ap, cnt in ar_to_en_cooc.items()
        if cnt.most_common(1)[0][1] >= 2
    }
    learned_en_ar = {
        ep: cnt.most_common(1)[0][0]
        for ep, cnt in en_to_ar_cooc.items()
        if cnt.most_common(1)[0][1] >= 2
    }
    return learned_ar_en, learned_en_ar


class Layer1BilingualEnricher:
    """
    Executes Layer 1 on ANY store catalog:
      1. Audits raw script coverage & catalog quality issues.
      2. Mines bilingual phrase alignments & brand vocabulary from the store itself.
      3. Ensures every product has both Arabic (`name_ar`) and English (`name_en`) forms.
      4. Cleans residual wrong-script words and indexes phonetic/typo aliases.
    """

    def __init__(
        self,
        lexicon: BilingualLexicon | None = None,
        external_translator: TranslatorBackend | None = None,
    ) -> None:
        self.lexicon = lexicon or BilingualLexicon()
        self.external_translator = external_translator

    def _translate_ar_fragment_to_en(
        self,
        text_ar: str,
        learned_ar_en: dict[str, str],
    ) -> str:
        norm = normalize_arabic(text_ar).strip()
        if not norm:
            return ""
        # Check exact learned or lexicon phrase match (longest first)
        combined_phrases = {**self.lexicon.phrase_ar_to_en, **learned_ar_en}
        if norm in combined_phrases:
            return combined_phrases[norm]

        words = norm.split()
        out_parts: list[str] = []
        i = 0
        while i < len(words):
            matched = False
            for span_len in (3, 2, 1):
                if i + span_len <= len(words):
                    phrase = " ".join(words[i : i + span_len])
                    # Also try stripping leading "ال" for 1-word lookup
                    alt = phrase[2:] if (span_len == 1 and phrase.startswith("ال") and len(phrase) > 4) else None
                    if phrase in combined_phrases:
                        out_parts.append(combined_phrases[phrase])
                        i += span_len
                        matched = True
                        break
                    if alt and alt in combined_phrases:
                        out_parts.append(combined_phrases[alt])
                        i += span_len
                        matched = True
                        break
            if not matched:
                if self.external_translator:
                    tr = self.external_translator.translate(words[i], "ar", "en").strip()
                    out_parts.append(tr or transliterate_ar_token_to_en(words[i]))
                else:
                    out_parts.append(transliterate_ar_token_to_en(words[i]))
                i += 1

        joined = " ".join(p for p in out_parts if p).strip()
        return re.sub(r"\s+", " ", joined)

    def _translate_en_fragment_to_ar(
        self,
        text_en: str,
        learned_en_ar: dict[str, str],
    ) -> str:
        words = re.findall(r"[A-Za-z0-9+\-]+", text_en or "")
        if not words:
            return ""
        combined = {**self.lexicon.en_to_ar_map, **learned_en_ar}
        low_full = " ".join(w.lower() for w in words)
        if low_full in combined:
            return combined[low_full]

        out_parts: list[str] = []
        i = 0
        while i < len(words):
            matched = False
            for span_len in (2, 1):
                if i + span_len <= len(words):
                    phrase = " ".join(w.lower() for w in words[i : i + span_len])
                    if phrase in combined:
                        out_parts.append(combined[phrase])
                        i += span_len
                        matched = True
                        break
            if not matched:
                tok = words[i]
                low_t = tok.lower()
                if low_t.isdigit() or re.fullmatch(r"\d+[A-Za-z]*", low_t):
                    out_parts.append(tok)
                elif self.external_translator:
                    tr = self.external_translator.translate(tok, "en", "ar").strip()
                    out_parts.append(tr or transliterate_en_token_to_ar(tok))
                else:
                    out_parts.append(transliterate_en_token_to_ar(tok))
                i += 1
        return re.sub(r"\s+", " ", " ".join(p for p in out_parts if p)).strip()

    def _ensure_english_clean(self, text: str, learned_ar_en: dict[str, str]) -> tuple[str, bool]:
        """Replace any Arabic spans inside an English title with English translation/transliteration."""
        if not text:
            return "", False
        if not RE_ARABIC.search(text):
            return text.strip(), False

        def _repl(m: re.Match[str]) -> str:
            tr = self._translate_ar_fragment_to_en(m.group(0), learned_ar_en)
            return tr.title() if tr else m.group(0)

        converted = RE_ARABIC_SPAN.sub(_repl, text)
        converted = re.sub(r"[()\[\]{}]+", " ", converted)
        converted = re.sub(r"\s+", " ", converted).strip()
        return converted, True

    def _build_arabic_from_mixed_or_en(self, text: str, learned_en_ar: dict[str, str]) -> str:
        """Convert pure English or mixed title into readable Arabic + transliterated terms."""
        if not text:
            return ""
        # Keep any existing Arabic spans intact, translate/transliterate Latin spans
        parts: list[str] = []
        last = 0
        for m in RE_LATIN_SPAN.finditer(text):
            if m.start() > last:
                parts.append(text[last : m.start()])
            tr = self._translate_en_fragment_to_ar(m.group(0), learned_en_ar)
            parts.append(tr or m.group(0))
            last = m.end()
        if last < len(text):
            parts.append(text[last:])
        res = re.sub(r"\s+", " ", "".join(parts)).strip(" -/|—")
        return res

    @staticmethod
    def _audit_catalog(products: list[CatalogProduct], typo_map: dict[str, str]) -> dict[str, Any]:
        stats = {
            "total_products": len(products),
            "already_dual_language": 0,
            "arabic_only": 0,
            "english_only": 0,
            "missing_both": 0,
            "en_has_arabic_noise": 0,
            "ar_has_latin_tokens": 0,
            "missing_brand": 0,
            "catalog_typos_detected": 0,
        }
        for p in products:
            ar_s = detect_scripts(p.name_ar)
            en_s = detect_scripts(p.name_en)
            ar_ok = ar_s["has_arabic"]
            en_ok = en_s["has_latin"]
            if ar_ok and en_ok:
                stats["already_dual_language"] += 1
            elif ar_ok and not en_ok:
                stats["arabic_only"] += 1
            elif en_ok and not ar_ok:
                stats["english_only"] += 1
            else:
                stats["missing_both"] += 1

            if en_s["has_arabic"]:
                stats["en_has_arabic_noise"] += 1
            if ar_s["has_latin"]:
                stats["ar_has_latin_tokens"] += 1
            if not p.brand or normalize_arabic(p.brand).strip() in ("غير محدد", "unknown", "generic", "none", "-"):
                stats["missing_brand"] += 1
            blob = f"{p.name_ar} {p.name_en} {p.description_ar} {p.description_en}".lower()
            if any(re.search(rf"\b{re.escape(bad)}\b", blob) for bad in typo_map):
                stats["catalog_typos_detected"] += 1
        return stats

    def enrich_catalog(
        self,
        products: list[CatalogProduct],
        categories: list[CategoryMetadata] | None = None,
    ) -> tuple[list[CatalogProduct], list[CategoryMetadata], dict[str, Any]]:
        """
        Run full Layer 1 enrichment on any store catalog and return:
          (enriched_products, enriched_categories, report)
        """
        cat_list = [CategoryMetadata(**c.to_dict()) for c in (categories or [])]
        raw_products = [CatalogProduct.from_dict(p.to_dict()) for p in products]

        before_audit = self._audit_catalog(raw_products, self.lexicon.catalog_typo_fixes)

        # Step 1: Mine store-specific bilingual phrase alignments & known store brands
        learned_ar_en, learned_en_ar = learn_store_bilingual_alignments(raw_products)
        known_brands: dict[str, str] = {}
        for p in raw_products:
            b = (p.brand or "").strip()
            if b and normalize_arabic(b) not in ("غير محدد", "unknown", "generic", "none", "-"):
                known_brands[b.lower()] = b

        # Enrich categories themselves so both languages exist on every category
        for c in cat_list:
            if not RE_ARABIC.search(c.name_ar) and RE_LATIN.search(c.name_en or c.name_ar):
                c.name_ar = self._build_arabic_from_mixed_or_en(c.name_en or c.name_ar, learned_en_ar)
            if not RE_LATIN.search(c.name_en) and RE_ARABIC.search(c.name_ar or c.name_en):
                c.name_en = self._translate_ar_fragment_to_en(c.name_ar or c.name_en, learned_ar_en).title()

        cat_lookup = {c.id: c for c in cat_list}

        inferred_brand_count = 0
        repaired_typos_count = 0
        samples: list[dict[str, Any]] = []
        enriched: list[CatalogProduct] = []

        for p in raw_products:
            raw_ar_orig = (p.name_ar or p.name_raw or "").strip()
            raw_en_orig = (p.name_en or "").strip()
            if not p.name_raw:
                p.name_raw = raw_ar_orig or raw_en_orig

            aliases: list[str] = list(p.bilingual_aliases)
            if raw_ar_orig:
                aliases.append(raw_ar_orig)
            if raw_en_orig and raw_en_orig != raw_ar_orig:
                aliases.append(raw_en_orig)

            # Attach category bilingual labels if missing
            if p.category_id in cat_lookup:
                cm = cat_lookup[p.category_id]
                if not p.category_ar:
                    p.category_ar = cm.name_ar
                if not p.category_en:
                    p.category_en = cm.name_en
            else:
                if not p.category_ar and p.category_en:
                    p.category_ar = self._build_arabic_from_mixed_or_en(p.category_en, learned_en_ar)
                if not p.category_en and p.category_ar:
                    p.category_en = self._translate_ar_fragment_to_en(p.category_ar, learned_ar_en).title()

            # Infer brand from store's own known brands if brand is missing / generic
            if (not p.brand or normalize_arabic(p.brand) in ("غير محدد", "unknown", "generic", "-")) and known_brands:
                title_low = f"{raw_ar_orig} {raw_en_orig}".lower()
                for b_low, b_orig in known_brands.items():
                    if len(b_low) >= 3 and re.search(rf"\b{re.escape(b_low)}\b", title_low):
                        p.brand = b_orig
                        inferred_brand_count += 1
                        break

            # Ensure name_en has clean English (translate missing or embedded Arabic tokens)
            en_candidate = raw_en_orig or raw_ar_orig
            en_clean, had_ar_noise = self._ensure_english_clean(en_candidate, learned_ar_en)
            if not RE_LATIN.search(en_clean):
                en_clean = self._translate_ar_fragment_to_en(raw_ar_orig or en_candidate, learned_ar_en)
            # Title-case pure lowercase phrases gently while preserving model codes
            p.name_en = en_clean or p.id

            # Ensure name_ar has clean Arabic (translate/transliterate pure English or mixed)
            ar_candidate = raw_ar_orig or raw_en_orig
            if RE_ARABIC.search(ar_candidate):
                p.name_ar = ar_candidate
                # Also create a fully-Arabicized alias when raw Arabic contains Latin brand tokens
                if RE_LATIN.search(ar_candidate):
                    pure_ar = self._build_arabic_from_mixed_or_en(ar_candidate, learned_en_ar)
                    if pure_ar:
                        aliases.append(pure_ar)
            else:
                ar_built = self._build_arabic_from_mixed_or_en(ar_candidate, learned_en_ar)
                # Keep original brand/model in parentheses for readability + add pure Arabic alias
                p.name_ar = f"{ar_built} ({raw_ar_orig})" if (ar_built and raw_ar_orig) else (ar_built or ar_candidate)
                if ar_built:
                    aliases.append(ar_built)

            # Repair catalog typos cleanly by adding corrected aliases (additive, non-destructive)
            blob_low = f"{p.name_ar} {p.name_en} {p.description_ar} {p.description_en}".lower()
            fixed_here = False
            for bad, good in self.lexicon.catalog_typo_fixes.items():
                if re.search(rf"\b{re.escape(bad)}\b", blob_low):
                    aliases.append(good)
                    p.name_en = re.sub(rf"\b{re.escape(bad)}\b", good, p.name_en, flags=re.IGNORECASE)
                    fixed_here = True
            if fixed_here:
                repaired_typos_count += 1

            # Also add English translation of componentsList or tags if present
            if isinstance(p.attributes.get("components_list"), list):
                for comp in p.attributes["components_list"]:
                    comp_en = self._ensure_english_clean(str(comp), learned_ar_en)[0]
                    comp_ar = self._build_arabic_from_mixed_or_en(str(comp), learned_en_ar)
                    aliases.extend([str(comp), comp_en, comp_ar])

            # Ensure description fields also have fallback bilingual summary
            if not p.description_ar and p.description_en:
                p.description_ar = self._build_arabic_from_mixed_or_en(p.description_en[:200], learned_en_ar)
            if not p.description_en and p.description_ar:
                p.description_en = self._ensure_english_clean(p.description_ar[:200], learned_ar_en)[0]

            p.bilingual_aliases = unique_preserve_order(a.strip() for a in aliases if a and a.strip())
            p.enrichment_meta = {
                "has_arabic_title": bool(RE_ARABIC.search(p.name_ar)),
                "has_english_title": bool(RE_LATIN.search(p.name_en)),
                "cleaned_en_arabic_noise": had_ar_noise,
                "typo_repaired": fixed_here,
            }
            enriched.append(p)

            if len(samples) < 12 and (
                raw_ar_orig != p.name_ar or raw_en_orig != p.name_en or had_ar_noise
            ):
                samples.append({
                    "id": p.id,
                    "raw_ar": raw_ar_orig,
                    "raw_en": raw_en_orig,
                    "enriched_ar": p.name_ar,
                    "enriched_en": p.name_en,
                    "brand": p.brand,
                })

        after_audit = self._audit_catalog(enriched, {})
        total = max(len(enriched), 1)
        report = {
            "before_audit": before_audit,
            "after_audit": after_audit,
            "dual_language_coverage_pct": round(100.0 * after_audit["already_dual_language"] / total, 2),
            "learned_store_alignments": len(learned_ar_en),
            "learned_alignment_samples": dict(list(learned_ar_en.items())[:15]),
            "inferred_brands_count": inferred_brand_count,
            "repaired_catalog_typos": repaired_typos_count,
            "transformation_samples": samples,
        }
        return enriched, cat_list, report
