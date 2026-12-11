"""Text cleaning, Arabic/English normalization, stopwords, stemming, and tokenization (Lectures 3, 4, 5)."""

from __future__ import annotations

import html
import re
import unicodedata
from typing import Iterable

# Unicode character ranges
RE_ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
RE_LATIN = re.compile(r"[A-Za-z]")
RE_ARABIC_SPAN = re.compile(r"[\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+)*")
RE_LATIN_SPAN = re.compile(r"[A-Za-z0-9][A-Za-z0-9+\-._]*(?:\s+[A-Za-z0-9+\-._]+)*")

# Arabic normalization patterns
RE_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
RE_TATWEEL = re.compile(r"\u0640+")
RE_HTML_TAGS = re.compile(r"<[^>]+>")
RE_URLS = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
RE_MULTI_SPACE = re.compile(r"\s+")
RE_ELONGATION = re.compile(r"([A-Za-z\u0600-\u06FF])\1{2,}")
RE_PUNCT_NOISE = re.compile(r"[^\w\s\u0600-\u06FF+\-]", re.UNICODE)
RE_CAMEL_SPLIT = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
RE_ALPHA_DIGIT = re.compile(r"(?<=[A-Za-z\u0600-\u06FF])(?=\d)|(?<=\d)(?=[A-Za-z\u0600-\u06FF])")

ARABIC_DIGIT_MAP = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
ARABIC_CHAR_MAP = str.maketrans({
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ٱ": "ا",
    "ة": "ه",
    "ى": "ي",
    "ؤ": "و",
    "ئ": "ي",
    "گ": "ج",
    "پ": "ب",
    "چ": "ج",
    "ڤ": "ف",
})

# Conversational & syntactic stopwords that do NOT identify a product or intent filter.
# Intent words ("عروض", "أرخص", "تحت", "أقل من") are handled by intent_parser BEFORE filtering!
CONVERSATIONAL_STOPWORDS: set[str] = {
    # Egyptian / Arabic conversational filler
    "عاوز", "عايز", "عاوزه", "عايزه", "محتاج", "محتاجه", "ابغي", "ابغى", "اريد",
    "لو", "سمحت", "سمحتم", "ممكن", "ممكنش", "عندكم", "عندك", "في", "فيه", "هل",
    "يوجد", "موجوده", "بكام", "بكم", "سعر", "تمن", "ثمن", "تكلفه", "اشتري",
    "شراء", "اجيب", "هات", "اديني", "ابحث", "بدور", "دور", "واحد", "واحده",
    "حاجه", "حاجة", "شويه", "شوية", "بتاع", "بتاعه", "بتوع", "الي", "اللي",
    "اللى", "ده", "دي", "دول", "هنا", "هناك", "كده", "بس", "يعني", "يا",
    "من", "الي", "إلى", "علي", "على", "عن", "مع", "او", "أو", "و", "ثم",
    "ل", "ال", "كل", "اي", "أي", "جدا", "قوي", "خالص", "زي", "مثل", "نوع",
    # English conversational filler & standard stopwords
    "i", "me", "my", "we", "you", "want", "need", "looking", "search", "find",
    "get", "buy", "purchase", "show", "give", "please", "pls", "have", "do",
    "does", "is", "are", "was", "were", "be", "the", "a", "an", "of", "in",
    "on", "at", "to", "for", "with", "and", "or", "by", "from", "this", "that",
    "these", "those", "any", "some", "item", "product", "products", "thing",
    "something", "how", "much", "cost", "costs",
}

ARABIC_PREFIXES = ("وال", "بال", "كال", "فال", "ولل", "لل", "ال")
ARABIC_SUFFIXES = ("ات", "ون", "ين", "ان", "ها", "هم", "ه", "ي")
ENGLISH_SINGULAR_EXCEPTIONS = {
    "plus", "express", "ios", "macos", "windows", "series", "business",
    "wireless", "lens", "glass", "pro", "ai", "usb", "led", "lcd", "anc",
    "fps", "pcs", "gps", "nfc", "sms", "ads",
}


def detect_scripts(text: str) -> dict[str, Any]:
    """Return script coverage flags and character counts using Lec 5 regex."""
    text = text or ""
    ar_count = len(RE_ARABIC.findall(text))
    en_count = len(RE_LATIN.findall(text))
    total_alpha = max(ar_count + en_count, 1)
    return {
        "has_arabic": ar_count > 0,
        "has_latin": en_count > 0,
        "arabic_chars": ar_count,
        "latin_chars": en_count,
        "arabic_ratio": round(ar_count / total_alpha, 3),
        "latin_ratio": round(en_count / total_alpha, 3),
    }


def strip_noise_regex(text: str) -> str:
    """Clean HTML, URLs, decorative symbols, and normalize whitespace."""
    if not text:
        return ""
    cleaned = html.unescape(str(text))
    cleaned = unicodedata.normalize("NFKC", cleaned)
    cleaned = RE_URLS.sub(" ", cleaned)
    cleaned = RE_HTML_TAGS.sub(" ", cleaned)
    # Keep letters, Arabic, digits, +, -, space
    cleaned = RE_PUNCT_NOISE.sub(" ", cleaned)
    cleaned = RE_MULTI_SPACE.sub(" ", cleaned).strip()
    return cleaned


def normalize_arabic(text: str, collapse_elongation: bool = True) -> str:
    """Normalize Arabic letters, diacritics, tatweel, and Arabic-Indic numerals."""
    if not text:
        return ""
    out = RE_ARABIC_DIACRITICS.sub("", text)
    out = RE_TATWEEL.sub("", out)
    out = out.translate(ARABIC_DIGIT_MAP)
    out = out.translate(ARABIC_CHAR_MAP)
    if collapse_elongation:
        out = RE_ELONGATION.sub(r"\1", out)
    return out


def normalize_text(text: str, strip_noise: bool = True) -> str:
    """Full bilingual normalization pipeline preserving key numbers and model tokens."""
    if not text:
        return ""
    out = strip_noise_regex(text) if strip_noise else unicodedata.normalize("NFKC", str(text))
    out = normalize_arabic(out)
    out = out.lower()
    # Treat standalone slashes/dashes/plus separators cleanly while preserving hyphens inside model codes?
    # Better: keep both normalized spaces for tokens
    out = RE_MULTI_SPACE.sub(" ", out).strip()
    return out


def light_stem_arabic(token: str) -> str:
    """Conservative Arabic light stemmer preserving >= 3 char stems (Lec 3 & 4)."""
    if not token or not RE_ARABIC.search(token):
        return token
    stem = normalize_arabic(token)
    for pref in ARABIC_PREFIXES:
        if stem.startswith(pref) and len(stem) - len(pref) >= 3:
            stem = stem[len(pref):]
            break
    for suff in ARABIC_SUFFIXES:
        if stem.endswith(suff) and len(stem) - len(suff) >= 3:
            stem = stem[: -len(suff)]
            break
    return stem


def light_stem_english(token: str) -> str:
    """Lightweight rule-based English plural/inflection normalization."""
    if not token or not RE_LATIN.search(token):
        return token
    w = token.lower()
    if w in ENGLISH_SINGULAR_EXCEPTIONS or len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("es") and len(w) > 4 and w[-3] in ("s", "x", "z", "h"):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def split_subwords(token: str) -> list[str]:
    """Split CamelCase, hyphenated SKUs, and alpha-digit compounds into subwords (Lec 4)."""
    if not token:
        return []
    parts: list[str] = [token.lower()]
    # Hyphen/plus splits (e.g., JR-PBF12 -> jr, pbf12; K12 -> k, 12; Type-C -> type, c)
    for chunk in re.split(r"[\-+_./]+", token):
        if chunk:
            camel_split = RE_CAMEL_SPLIT.sub(" ", chunk)
            for sub in camel_split.split():
                sub_norm = normalize_text(sub, strip_noise=False)
                if sub_norm and sub_norm not in parts:
                    parts.append(sub_norm)
                alpha_num = RE_ALPHA_DIGIT.sub(" ", sub_norm)
                for p in alpha_num.split():
                    if p and p not in parts:
                        parts.append(p)
    return parts


def tokenize_words(
    text: str,
    remove_stopwords: bool = True,
    include_stems: bool = True,
    include_subwords: bool = True,
) -> tuple[list[str], list[str]]:
    """
    Tokenize normalized text into content tokens and record removed stopwords.
    Returns (tokens, removed_stopwords).
    """
    if not text:
        return [], []
    # Run CamelCase split BEFORE lowercasing for English tokens like ChatGPT -> Chat GPT
    raw_cleaned = strip_noise_regex(text)
    raw_words = raw_cleaned.split()

    tokens: list[str] = []
    removed: list[str] = []
    seen_order: set[str] = set()

    def _emit(t: str) -> None:
        if t and t not in seen_order:
            seen_order.add(t)
            tokens.append(t)

    for raw_w in raw_words:
        # Handle glued Arabic/English + digits before punctuation
        norm_w = normalize_text(raw_w, strip_noise=False)
        if not norm_w:
            continue

        sub_candidates = split_subwords(raw_w) if include_subwords else [norm_w]
        norm_base = re.sub(r"^[\-+]+|[\-+]+$", "", norm_w)
        if not norm_base:
            continue

        if remove_stopwords and norm_base in CONVERSATIONAL_STOPWORDS:
            removed.append(norm_base)
            continue

        # Also check Arabic without leading "ال" for stopword check? Keep conservative.
        _emit(norm_base)

        if include_subwords:
            for sw in sub_candidates:
                sw_clean = re.sub(r"^[\-+]+|[\-+]+$", "", sw)
                if sw_clean and len(sw_clean) >= 2:
                    if remove_stopwords and sw_clean in CONVERSATIONAL_STOPWORDS:
                        continue
                    _emit(sw_clean)

        if include_stems:
            stem = (
                light_stem_arabic(norm_base)
                if RE_ARABIC.search(norm_base)
                else light_stem_english(norm_base)
            )
            if stem and stem != norm_base and len(stem) >= 2:
                if not (remove_stopwords and stem in CONVERSATIONAL_STOPWORDS):
                    _emit(stem)

    return tokens, removed


def tokenize_char_ngrams(text: str, n_min: int = 3, n_max: int = 5) -> list[str]:
    """Generate word-bounded character n-grams (Lec 7)."""
    norm = normalize_text(text)
    grams: list[str] = []
    for word in norm.split():
        padded = f"<{word}>"
        for n in range(n_min, n_max + 1):
            if len(padded) >= n:
                for i in range(len(padded) - n + 1):
                    grams.append(padded[i : i + n])
    return grams


def unique_preserve_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for x in items:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out
