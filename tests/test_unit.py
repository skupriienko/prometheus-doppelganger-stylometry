"""Unit tests for prometheus-doppelganger-stylometry."""

from __future__ import annotations

import pytest

from prometheus_doppelganger_stylometry import (
    build_foresight_tree,
    check_license_status,
    purify_corporate_jargon,
    verify_author_stylometry,
)


def test_license_status() -> None:
    st = check_license_status()
    assert st.spdx_id == "Apache-2.0"
    assert st.osi_approved is True


def test_stylometry_matches_self_and_detects_ai_slop() -> None:
    author_text = (
        "We measured the queue latency under load. It stayed flat at four milliseconds. "
        "Then the worker pool hit a lock, and the tail spiked."
    )
    rep = verify_author_stylometry(author_text, baseline_text=author_text)
    assert rep.baseline_divergence == 0.0
    assert rep.authorship_match is True
    assert rep.ai_slop_score == 0.0

    slop_text = (
        "In today's fast-paced world, we must delve into the tapestry of robust, "
        "seamless solutions that serve as a testament and game-changer."
    )
    slop_rep = verify_author_stylometry(slop_text)
    assert slop_rep.ai_slop_score >= 0.75
    assert len(slop_rep.ai_slop_markers) >= 3


def test_foresight_tree_builds_three_orders() -> None:
    tree = build_foresight_tree("Enforce strict API rate limits", max_order=3)
    assert tree.max_order == 3
    assert len(tree.root_consequences) == 3
    assert tree.total_nodes > 9
    assert tree.risk_count >= 1


def test_purify_corporate_jargon_rewrites_buzzwords() -> None:
    raw = "We should leverage synergy to circle back and do a deep dive on low-hanging fruit."
    rep = purify_corporate_jargon(raw)
    assert rep.jargon_hits >= 4
    assert "use" in rep.purified_text.lower()
    assert "follow up" in rep.purified_text.lower()
    assert "detailed analysis" in rep.purified_text.lower()


def test_foresight_rejects_empty_or_invalid_order() -> None:
    with pytest.raises(ValueError):
        build_foresight_tree("   ")
    with pytest.raises(ValueError):
        build_foresight_tree("Deploy cache", max_order=9)


def test_stylometry_handles_empty_text() -> None:
    rep = verify_author_stylometry("")
    assert rep.word_count == 0
    assert rep.sentence_count == 0
    assert rep.mean_sentence_length == 0.0
