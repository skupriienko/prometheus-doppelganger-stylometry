"""CLI entrypoint for prometheus-doppelganger-stylometry."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import (
    build_foresight_tree,
    purify_corporate_jargon,
    verify_author_stylometry,
)


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for prometheus-doppelganger-stylometry CLI."""
    parser = argparse.ArgumentParser(
        prog="prometheus-doppelganger-stylometry",
        description=(
            "Authorial stylometry & AI-slop verifier, Prometheus consequence foresight tree "
            "builder, and Shoshin corporate-jargon purifier."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sty = sub.add_parser("stylometry", help="Verify stylometric fingerprint & AI-slop.")
    p_sty.add_argument("draft_file", help="Path to draft text file.")
    p_sty.add_argument("--reference", help="Optional baseline author text file.")
    p_sty.add_argument("--max-divergence", type=float, default=0.45)

    p_for = sub.add_parser("foresight", help="Build 2nd/3rd-order consequence foresight tree.")
    p_for.add_argument("action", help="Action or policy statement.")
    p_for.add_argument("--orders", type=int, default=3)

    p_pur = sub.add_parser("purify", help="Purify corporate jargon and cliches.")
    p_pur.add_argument("input_file", help="Path to text file to purify.")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run CLI command and return process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "stylometry":
        draft = Path(args.draft_file).read_text(encoding="utf-8")
        baseline = (
            Path(args.reference).read_text(encoding="utf-8") if args.reference else None
        )
        rep = verify_author_stylometry(
            draft, baseline_text=baseline, max_divergence=args.max_divergence
        )
        print(json.dumps(rep.to_dict(), indent=2))
        return 0 if (rep.authorship_match is None or rep.authorship_match) else 1

    if args.command == "foresight":
        tree = build_foresight_tree(args.action, max_order=args.orders)
        print(json.dumps(tree.to_dict(), indent=2))
        return 0

    if args.command == "purify":
        text = Path(args.input_file).read_text(encoding="utf-8")
        pur = purify_corporate_jargon(text)
        print(json.dumps(pur.to_dict(), indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
