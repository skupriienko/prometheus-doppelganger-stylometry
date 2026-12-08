# stylometry Technical Specification

**Version:** `0.1.1`  
**License:** `Apache-2.0`  
**Package:** `stylometry`

## 1. Problem & Scope

Detect AI-slop drift, corporate-jargon bloat, and unmodeled 2nd/3rd-order side effects before publishing: authorial stylometric fingerprinter, corporate-jargon purifier, and 3-order consequence foresight tree.

## 2. Module Architecture

- **`engine.py`**: `verify_author_stylometry`, `build_foresight_tree`, `purify_corporate_jargon`.
- **`models.py`**: Typed models (`StylometryReport`, `ForesightTreeReport`, `ConsequenceNode`, `PurifyReport`, `JargonReplacement`).
- **`cli.py` & `mcp_server.py`**: CLI (`stylometry`, `foresight`, `purify`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `stylometry` (subcommands: `stylometry`, `foresight`, `purify`)
- **MCP server:** `stylometry-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
