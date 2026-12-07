"""Typed data models for prometheus-doppelganger-stylometry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class StylometryReport:
    """Authorial stylometric fingerprint and AI-slop divergence report (#259)."""

    word_count: int
    sentence_count: int
    mean_sentence_length: float
    sentence_length_variance: float
    lexical_richness_ttr: float
    function_word_ratio: float
    top_function_bigrams: list[str]
    ai_slop_score: float
    ai_slop_markers: list[str]
    baseline_divergence: float | None
    authorship_match: bool | None

    def to_dict(self) -> dict[str, Any]:
        """Serialize stylometry report to dictionary."""
        return {
            "word_count": self.word_count,
            "sentence_count": self.sentence_count,
            "mean_sentence_length": round(self.mean_sentence_length, 4),
            "sentence_length_variance": round(self.sentence_length_variance, 4),
            "lexical_richness_ttr": round(self.lexical_richness_ttr, 4),
            "function_word_ratio": round(self.function_word_ratio, 4),
            "top_function_bigrams": list(self.top_function_bigrams),
            "ai_slop_score": round(self.ai_slop_score, 4),
            "ai_slop_markers": list(self.ai_slop_markers),
            "baseline_divergence": (
                round(self.baseline_divergence, 4)
                if self.baseline_divergence is not None
                else None
            ),
            "authorship_match": self.authorship_match,
        }


@dataclass(frozen=True)
class ConsequenceNode:
    """A node in a Prometheus 1st/2nd/3rd-order consequence foresight tree (#229)."""

    order: int
    domain: str
    consequence: str
    polarity: str
    children: list[ConsequenceNode] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize consequence node recursively to dictionary."""
        return {
            "order": self.order,
            "domain": self.domain,
            "consequence": self.consequence,
            "polarity": self.polarity,
            "children": [c.to_dict() for c in self.children],
        }


@dataclass(frozen=True)
class ForesightTreeReport:
    """Prometheus 2nd/3rd-order consequence foresight tree (#229)."""

    action: str
    max_order: int
    total_nodes: int
    risk_count: int
    root_consequences: list[ConsequenceNode]

    def to_dict(self) -> dict[str, Any]:
        """Serialize foresight tree report to dictionary."""
        return {
            "action": self.action,
            "max_order": self.max_order,
            "total_nodes": self.total_nodes,
            "risk_count": self.risk_count,
            "root_consequences": [c.to_dict() for c in self.root_consequences],
        }


@dataclass(frozen=True)
class JargonReplacement:
    """A single corporate-jargon or cliche replacement."""

    jargon: str
    replacement: str
    count: int

    def to_dict(self) -> dict[str, Any]:
        """Serialize replacement to dictionary."""
        return {
            "jargon": self.jargon,
            "replacement": self.replacement,
            "count": self.count,
        }


@dataclass(frozen=True)
class PurifyReport:
    """Shoshin corporate-jargon and cliche purification report (#224)."""

    original_text: str
    purified_text: str
    jargon_hits: int
    slop_density: float
    replacements: list[JargonReplacement]

    def to_dict(self) -> dict[str, Any]:
        """Serialize purify report to dictionary."""
        return {
            "original_text": self.original_text,
            "purified_text": self.purified_text,
            "jargon_hits": self.jargon_hits,
            "slop_density": round(self.slop_density, 4),
            "replacements": [r.to_dict() for r in self.replacements],
        }
