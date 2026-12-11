"""Minimum Edit Distance (DP + Backtrace) and Phonetic Spell Corrector (Lecture 4)."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Sequence

from .preprocessing import RE_ARABIC, normalize_arabic, normalize_text
from .schema import SpellCorrection


def min_edit_distance(
    source: str,
    target: str,
    ins_cost: int = 1,
    del_cost: int = 1,
    sub_cost: int = 2,
    with_backtrace: bool = False,
) -> tuple[int, list[str]]:
    """
    Compute Levenshtein Minimum Edit Distance via Dynamic Programming (Lec 4).
    Default weights match course slides (ins=1, del=1, sub=2 -> intention->execution = 8).
    Returns (distance, backtrace_ops).
    """
    n = len(source)
    m = len(target)
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        dp[i][0] = i * del_cost
    for j in range(1, m + 1):
        dp[0][j] = j * ins_cost

    for i in range(1, n + 1):
        s_ch = source[i - 1]
        for j in range(1, m + 1):
            t_ch = target[j - 1]
            cost_sub = 0 if s_ch == t_ch else sub_cost
            dp[i][j] = min(
                dp[i - 1][j] + del_cost,      # DOWN: deletion
                dp[i][j - 1] + ins_cost,      # LEFT: insertion
                dp[i - 1][j - 1] + cost_sub,  # DIAG: keep/substitute
            )

    distance = dp[n][m]
    if not with_backtrace:
        return distance, []

    ops: list[str] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            s_ch = source[i - 1]
            t_ch = target[j - 1]
            cost_sub = 0 if s_ch == t_ch else sub_cost
            if dp[i][j] == dp[i - 1][j - 1] + cost_sub:
                if s_ch == t_ch:
                    ops.append(f"KEEP('{s_ch}')")
                else:
                    ops.append(f"SUB('{s_ch}'->'{t_ch}')")
                i -= 1
                j -= 1
                continue
        if i > 0 and dp[i][j] == dp[i - 1][j] + del_cost:
            ops.append(f"DEL('{source[i - 1]}')")
            i -= 1
        else:
            ops.append(f"INS('{target[j - 1]}')")
            j -= 1

    ops.reverse()
    return distance, ops


def damerau_levenshtein_distance(source: str, target: str) -> int:
    """Optimal String Alignment / Damerau-Levenshtein (cost 1 incl. adjacent transposition)."""
    n, m = len(source), len(target)
    if n == 0:
        return m
    if m == 0:
        return n
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if source[i - 1] == target[j - 1] else 1
            best = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
            if (
                i > 1
                and j > 1
                and source[i - 1] == target[j - 2]
                and source[i - 2] == target[j - 1]
            ):
                best = min(best, dp[i - 2][j - 2] + 1)
            dp[i][j] = best
    return dp[n][m]


def phonetic_skeleton(token: str) -> str:
    """
    Build a consonant/phonetic skeleton preserving the initial letter while normalizing
    frequently swapped Arabic/English vowels and orthography variants (e.g. نتفلكس == نتفليكس).
    """
    t = normalize_text(token, strip_noise=False)
    if len(t) <= 3:
        return t

    if RE_ARABIC.search(t):
        t = normalize_arabic(t)
        # Keep first char, drop internal weak vowels ا و ي and duplicate consecutive letters
        first = t[0]
        rest = re.sub(r"[اوي]", "", t[1:])
        skel = first + rest
        return re.sub(r"(.)\1+", r"\1", skel)

    # Latin phonetic normalization
    t = t.replace("ph", "f").replace("ck", "k").replace("qu", "kw")
    first = t[0]
    rest = re.sub(r"[aeiouyh]", "", t[1:])
    skel = first + rest
    return re.sub(r"(.)\1+", r"\1", skel)


def _char_bigrams(word: str) -> set[str]:
    padded = f"<{word}>"
    return {padded[i : i + 2] for i in range(len(padded) - 1)}


class VocabularySpellCorrector:
    """
    Fast MED + Phonetic Vocabulary Spell Corrector trained purely from the store's own
    vocabulary (plus optional alias terms).
    """

    def __init__(self, vocab_counts: dict[str, int] | None = None) -> None:
        self.vocab_counts: Counter[str] = Counter(vocab_counts or {})
        self._by_length: dict[int, list[str]] = defaultdict(list)
        self._bigram_index: dict[str, set[str]] = defaultdict(set)
        self._phonetic_index: dict[str, list[str]] = defaultdict(list)
        if self.vocab_counts:
            self._build_index()

    def _build_index(self) -> None:
        self._by_length.clear()
        self._bigram_index.clear()
        self._phonetic_index.clear()
        for word in self.vocab_counts:
            if not word or word.isdigit() or len(word) < 3:
                continue
            self._by_length[len(word)].append(word)
            for bg in _char_bigrams(word):
                self._bigram_index[bg].add(word)
            skel = phonetic_skeleton(word)
            if len(skel) >= 3:
                self._phonetic_index[skel].append(word)

    def fit(self, corpus_tokens: Sequence[Sequence[str]], extra_vocab: Counter[str] | None = None) -> "VocabularySpellCorrector":
        counts: Counter[str] = Counter()
        for doc_tokens in corpus_tokens:
            counts.update(t for t in doc_tokens if t and not t.isdigit())
        if extra_vocab:
            counts.update(extra_vocab)
        self.vocab_counts = counts
        self._build_index()
        return self

    def correct_token(self, token: str, protected_words: set[str] | None = None) -> SpellCorrection | None:
        """
        Attempt to correct a noisy/misspelled token using store vocabulary.
        Returns None if token is already known, numeric, too short, or no high-confidence candidate exists.
        """
        norm = normalize_text(token, strip_noise=False)
        if not norm or norm.isdigit() or len(norm) < 4:
            return None
        if protected_words and norm in protected_words:
            return None
        if norm in self.vocab_counts and self.vocab_counts[norm] >= 1:
            return None

        # Candidate selection (fast index lookup)
        candidates: set[str] = set()
        max_len_diff = 2 if len(norm) <= 7 else 3
        bgs = _char_bigrams(norm)
        bg_hits: Counter[str] = Counter()
        for bg in bgs:
            for w in self._bigram_index.get(bg, ()):
                if abs(len(w) - len(norm)) <= max_len_diff:
                    bg_hits[w] += 1

        # Top bigram-overlapping words + phonetic skeleton matches + first-letter neighbors
        for w, _ in bg_hits.most_common(90):
            candidates.add(w)
        skel = phonetic_skeleton(norm)
        for w in self._phonetic_index.get(skel, ()):
            candidates.add(w)

        # Filter to same script when clear, unless empty
        is_ar = bool(RE_ARABIC.search(norm))
        same_script_cands = [w for w in candidates if bool(RE_ARABIC.search(w)) == is_ar]
        pool = same_script_cands if same_script_cands else list(candidates)
        if not pool:
            return None

        # Evaluate using Damerau typo distance + phonetic bonus + vocab frequency tie-break
        max_typo_dist = 1 if len(norm) <= 6 else (2 if len(norm) <= 9 else 3)
        best_word = None
        best_rank: tuple[float, int, float] | None = None  # lower is better

        for cand in pool:
            td = damerau_levenshtein_distance(norm, cand)
            same_first = norm[0] == cand[0]
            freq = self.vocab_counts[cand]
            skel_match = (phonetic_skeleton(cand) == skel) and (
                len(skel) >= 4 or (len(skel) >= 3 and len(norm) >= 5 and len(cand) >= 5 and same_first)
            )
            # High-frequency longer candidates (e.g. نتفليكس) allow 2 edits on >=6 char tokens with same initial
            allowed = max_typo_dist
            if skel_match:
                allowed = min(3, max_typo_dist + 1)
            elif len(norm) >= 6 and same_first and freq >= 5 and len(cand) >= 6:
                allowed = max(allowed, 2)
            if td > allowed:
                continue
            # Guard against cross-root hallucinations on different initial letters for short words
            if len(norm) <= 6 and not same_first and not (skel_match and freq >= 4):
                continue

            max_len = max(len(norm), len(cand))
            sim = 1.0 - (td / max_len)
            min_sim = 0.70 if not skel_match else 0.55
            if sim < min_sim:
                continue
            # Reject dubious edits onto very rare 1-occurrence catalog words if query word is <=6 chars and differs
            if len(norm) <= 6 and freq < 2 and not skel_match:
                continue

            first_pen = 0.0 if same_first else 0.35
            skel_bonus = -0.65 if skel_match else 0.0
            rank_score = td + first_pen + skel_bonus
            if best_rank is None or (rank_score, -freq) < (best_rank[0], best_rank[1]):
                best_rank = (rank_score, -freq, sim)
                best_word = cand

        if not best_word:
            return None

        course_dist, ops = min_edit_distance(norm, best_word, ins_cost=1, del_cost=1, sub_cost=2, with_backtrace=True)
        return SpellCorrection(
            original=token,
            corrected=best_word,
            edit_distance=course_dist,
            similarity=round(best_rank[2], 3) if best_rank else 0.0,
            backtrace_ops=ops,
            method="phonetic+med_dp" if phonetic_skeleton(best_word) == skel else "med_dp",
        )
