"""Property, mutation, and fuzz tests for prometheus-doppelganger-stylometry."""

from __future__ import annotations

import random

from prometheus_doppelganger_stylometry import (
    build_foresight_tree,
    purify_corporate_jargon,
    verify_author_stylometry,
)


def test_property_stylometry_metrics_bounded() -> None:
    rng = random.Random(55)
    vocab = ["the", "and", "of", "system", "code", "test", "run", "fast", "loop", "node"]
    for _ in range(20):
        sents = [
            " ".join(rng.choices(vocab, k=rng.randint(3, 12))) + "."
            for _ in range(rng.randint(1, 5))
        ]
        text = " ".join(sents)
        rep = verify_author_stylometry(text, baseline_text=text)
        assert 0.0 <= rep.lexical_richness_ttr <= 1.0
        assert 0.0 <= rep.function_word_ratio <= 1.0
        assert 0.0 <= rep.ai_slop_score <= 1.0
        assert rep.baseline_divergence == 0.0


def test_property_foresight_nodes_grow_with_order() -> None:
    t1 = build_foresight_tree("Rotate keys", max_order=1)
    t2 = build_foresight_tree("Rotate keys", max_order=2)
    t3 = build_foresight_tree("Rotate keys", max_order=3)
    assert t1.total_nodes < t2.total_nodes < t3.total_nodes


def test_mutation_injecting_ai_slop_raises_slop_score() -> None:
    clean = "We updated the parser to handle empty lines without allocating extra buffers."
    mutated = (
        clean
        + " Moreover, it is worth noting this seamless, robust tapestry is a game-changer."
    )
    assert (
        verify_author_stylometry(mutated).ai_slop_score
        > verify_author_stylometry(clean).ai_slop_score
    )


def test_mutation_purify_is_idempotent_after_replacement() -> None:
    raw = "Let us synergize and utilize bandwidth to move the needle."
    first = purify_corporate_jargon(raw)
    second = purify_corporate_jargon(first.purified_text)
    assert first.jargon_hits >= 3
    assert second.jargon_hits == 0


def test_fuzz_stylometry_and_purify_never_crash() -> None:
    rng = random.Random(314)
    for _ in range(25):
        text = "".join(rng.choices("abc the and of . ! ? leverage synergy ", k=rng.randint(0, 180)))
        rep = verify_author_stylometry(text)
        pur = purify_corporate_jargon(text)
        assert rep.word_count >= 0
        assert pur.slop_density >= 0.0
