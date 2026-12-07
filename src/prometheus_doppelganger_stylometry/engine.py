"""Core stylometry, foresight tree, and jargon purification engines."""

from __future__ import annotations

import math
import re
import statistics
from collections import Counter

from .models import (
    ConsequenceNode,
    ForesightTreeReport,
    JargonReplacement,
    PurifyReport,
    StylometryReport,
)

# ---------------------------------------------------------------------------
# 1. #259 Digital Doppelganger: Stylometric Fingerprint & AI-Slop Verifier
# ---------------------------------------------------------------------------

_FUNCTION_WORDS = frozenset(
    {
        "the",
        "and",
        "of",
        "to",
        "in",
        "a",
        "is",
        "that",
        "it",
        "for",
        "as",
        "with",
        "on",
        "by",
        "this",
        "be",
        "are",
        "or",
        "from",
        "at",
        "not",
        "but",
        "if",
        "we",
        "which",
        "an",
        "can",
        "will",
        "all",
        "their",
    }
)

_AI_SLOP_MARKERS: tuple[str, ...] = (
    "delve",
    "tapestry",
    "testament",
    "in today's fast-paced world",
    "moreover",
    "furthermore",
    "it is worth noting",
    "game-changer",
    "unlock the power",
    "seamless",
    "robust",
    "realm",
    "embark",
)

_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
_WORD_RE = re.compile(r"[A-Za-z']+")


def _extract_profile(text: str) -> tuple[list[str], list[int], Counter[str]]:
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(text.strip()) if s.strip()]
    sent_lengths = [len(_WORD_RE.findall(s)) for s in sentences]
    sent_lengths = [ln for ln in sent_lengths if ln > 0]
    words = [w.lower() for w in _WORD_RE.findall(text)]
    func_seq = [w for w in words if w in _FUNCTION_WORDS]
    bigrams: Counter[str] = Counter(
        f"{func_seq[i]} {func_seq[i + 1]}" for i in range(max(0, len(func_seq) - 1))
    )
    return words, sent_lengths, bigrams


def _cosine_distance(c1: Counter[str], c2: Counter[str]) -> float:
    if not c1 and not c2:
        return 0.0
    if not c1 or not c2:
        return 1.0
    keys = set(c1.keys()) | set(c2.keys())
    dot = sum(c1[k] * c2[k] for k in keys)
    norm1 = math.sqrt(sum(v * v for v in c1.values()))
    norm2 = math.sqrt(sum(v * v for v in c2.values()))
    if norm1 == 0.0 or norm2 == 0.0:
        return 1.0
    sim = max(0.0, min(1.0, dot / (norm1 * norm2)))
    dist = 1.0 - sim
    return 0.0 if dist < 1e-12 else dist


def verify_author_stylometry(
    text: str,
    baseline_text: str | None = None,
    max_divergence: float = 0.45,
) -> StylometryReport:
    """Compute authorial stylometric fingerprint, AI-slop score, and baseline divergence."""
    words, sent_lengths, bigrams = _extract_profile(text)
    word_count = len(words)
    sentence_count = len(sent_lengths)
    mean_len = statistics.mean(sent_lengths) if sent_lengths else 0.0
    var_len = statistics.pvariance(sent_lengths) if len(sent_lengths) > 1 else 0.0
    ttr = (len(set(words)) / word_count) if word_count > 0 else 0.0
    func_count = sum(1 for w in words if w in _FUNCTION_WORDS)
    func_ratio = (func_count / word_count) if word_count > 0 else 0.0

    lowered = text.lower()
    slop_hits = [m for m in _AI_SLOP_MARKERS if m in lowered]
    slop_score = min(1.0, len(slop_hits) / 4.0)

    top_bigrams = [bg for bg, _ in bigrams.most_common(5)]

    divergence: float | None = None
    match: bool | None = None
    if baseline_text is not None:
        base_words, base_lens, base_bigrams = _extract_profile(baseline_text)
        bg_dist = _cosine_distance(bigrams, base_bigrams)
        base_mean = statistics.mean(base_lens) if base_lens else 0.0
        len_dist = min(1.0, abs(mean_len - base_mean) / max(1.0, base_mean, mean_len))
        base_ttr = (len(set(base_words)) / len(base_words)) if base_words else 0.0
        ttr_dist = min(1.0, abs(ttr - base_ttr))
        divergence = 0.5 * bg_dist + 0.3 * len_dist + 0.2 * ttr_dist
        match = divergence <= max_divergence

    return StylometryReport(
        word_count=word_count,
        sentence_count=sentence_count,
        mean_sentence_length=mean_len,
        sentence_length_variance=var_len,
        lexical_richness_ttr=ttr,
        function_word_ratio=func_ratio,
        top_function_bigrams=top_bigrams,
        ai_slop_score=slop_score,
        ai_slop_markers=slop_hits,
        baseline_divergence=divergence,
        authorship_match=match,
    )


# ---------------------------------------------------------------------------
# 2. #229 Prometheus: 2nd/3rd-Order Consequence Foresight Tree Builder
# ---------------------------------------------------------------------------

_DOMAIN_BRANCHES: tuple[tuple[str, str, str], ...] = (
    ("Operations", "Immediate workflow or policy friction for operators", "risk"),
    ("Incentives", "Agents optimize around the new constraint", "neutral"),
    ("Reliability", "Reduced blast radius on the primary failure mode", "opportunity"),
)


def _expand_consequence(
    action: str,
    domain: str,
    summary: str,
    polarity: str,
    order: int,
    max_order: int,
) -> ConsequenceNode:
    children: list[ConsequenceNode] = []
    if order < max_order:
        if order == 1:
            children.append(
                _expand_consequence(
                    action,
                    domain,
                    f"2nd-order adaptation in {domain.lower()} to '{action[:40]}'",
                    "risk" if polarity == "opportunity" else "neutral",
                    order + 1,
                    max_order,
                )
            )
            children.append(
                _expand_consequence(
                    action,
                    domain,
                    f"2nd-order feedback loop amplifies {domain.lower()} telemetry",
                    "opportunity",
                    order + 1,
                    max_order,
                )
            )
        else:
            children.append(
                _expand_consequence(
                    action,
                    domain,
                    f"3rd-order structural equilibrium in {domain.lower()}",
                    polarity,
                    order + 1,
                    max_order,
                )
            )
    return ConsequenceNode(
        order=order,
        domain=domain,
        consequence=summary,
        polarity=polarity,
        children=children,
    )


def _count_nodes(nodes: list[ConsequenceNode]) -> tuple[int, int]:
    total = 0
    risks = 0
    for node in nodes:
        total += 1
        if node.polarity == "risk":
            risks += 1
        c_total, c_risks = _count_nodes(node.children)
        total += c_total
        risks += c_risks
    return total, risks


def build_foresight_tree(action: str, max_order: int = 3) -> ForesightTreeReport:
    """Build a deterministic 1st/2nd/3rd-order consequence foresight tree."""
    cleaned = action.strip()
    if not cleaned:
        raise ValueError("Action text must be non-empty")
    if not 1 <= max_order <= 4:
        raise ValueError("max_order must be in [1, 4]")

    roots = [
        _expand_consequence(
            cleaned,
            domain,
            f"{summary}: '{cleaned[:48]}'",
            polarity,
            1,
            max_order,
        )
        for domain, summary, polarity in _DOMAIN_BRANCHES
    ]
    total_nodes, risk_count = _count_nodes(roots)
    return ForesightTreeReport(
        action=cleaned,
        max_order=max_order,
        total_nodes=total_nodes,
        risk_count=risk_count,
        root_consequences=roots,
    )


# ---------------------------------------------------------------------------
# 3. #224 Shoshin Reflective Filter: Corporate-Jargon & Cliche Purifier
# ---------------------------------------------------------------------------

_JARGON_MAP: tuple[tuple[str, str], ...] = (
    ("synergize", "combine"),
    ("synergy", "joint benefit"),
    ("leverage", "use"),
    ("utilize", "use"),
    ("paradigm shift", "fundamental change"),
    ("circle back", "follow up"),
    ("low-hanging fruit", "easy wins"),
    ("move the needle", "make measurable progress"),
    ("deep dive", "detailed analysis"),
    ("bandwidth", "capacity"),
    ("delve into", "examine"),
    ("game-changer", "major improvement"),
    ("at the end of the day", "ultimately"),
    ("think outside the box", "explore unconventional options"),
    ("best-in-class", "top-performing"),
)


def purify_corporate_jargon(text: str) -> PurifyReport:
    """Strip corporate jargon and cliches, returning a plain-English rewrite."""
    purified = text
    replacements: list[JargonReplacement] = []
    total_hits = 0

    for jargon, plain in _JARGON_MAP:
        pattern = re.compile(rf"\b{re.escape(jargon)}\b", re.IGNORECASE)
        matches = pattern.findall(purified)
        if matches:
            count = len(matches)
            total_hits += count
            purified = pattern.sub(plain, purified)
            replacements.append(JargonReplacement(jargon=jargon, replacement=plain, count=count))

    word_count = max(1, len(_WORD_RE.findall(text)))
    slop_density = min(1.0, total_hits / word_count)

    return PurifyReport(
        original_text=text,
        purified_text=purified,
        jargon_hits=total_hits,
        slop_density=slop_density,
        replacements=replacements,
    )
