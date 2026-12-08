"""Quickstart example for stylometry."""
from stylometry import (
    build_foresight_tree,
    purify_corporate_jargon,
    verify_author_stylometry,
)

rep = verify_author_stylometry("Short clear sentences keep readers focused. Measure every claim.")
assert rep.word_count > 0

pur = purify_corporate_jargon("We will leverage synergy to circle back on deliverables.")
assert pur.jargon_hits >= 1

tree = build_foresight_tree("Remove rate limits on public API", max_order=3)
assert tree.total_nodes > 0
print("stylometry quickstart OK:", pur.jargon_hits, tree.total_nodes)
