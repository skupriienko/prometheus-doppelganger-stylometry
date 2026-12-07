# Prometheus Doppelganger Stylometry

Authorial stylometry & AI-slop verifier, 2nd/3rd-order consequence foresight tree builder, and Shoshin corporate-jargon purifier.

[![CI](https://github.com/skupriienko/prometheus-doppelganger-stylometry/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/prometheus-doppelganger-stylometry/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## Why It Exists & First-Principles Architecture

Automated writing pipelines quickly drift away from an author's voice into generic corporate jargon, while decisions made without multi-order consequence mapping create avoidable regressions. `prometheus-doppelganger-stylometry` measures stylometric voice similarity, builds 2nd/3rd-order foresight trees, and strips hollow corporate buzzwords into plain language.

| Module | Responsibility |
| :--- | :--- |
| `engine.py` | Authorial stylometry verifier, Prometheus foresight tree builder, and Shoshin jargon purifier |
| `models.py` | Typed reports (`StylometryReport`, `ForesightTreeReport`, `PurifyReport`, `ConsequenceNode`, `JargonReplacement`) |
| `cli.py` | CLI with `stylometry`, `foresight`, and `purify` subcommands |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (`2026-07-28`) |
| `license_guard.py` | Apache-2.0 open-source license status guard |

## Installation

```bash
pip install "git+https://github.com/skupriienko/prometheus-doppelganger-stylometry.git"
```

## CLI Quickstart

```bash
python -m prometheus_doppelganger_stylometry.cli stylometry --baseline author.txt --candidate draft.txt
python -m prometheus_doppelganger_stylometry.cli foresight --action "Deprecate v1 API" --depth 3
python -m prometheus_doppelganger_stylometry.cli purify --input memo.txt
```

## Python API Quickstart

```python
from prometheus_doppelganger_stylometry import (
    verify_author_stylometry,
    build_foresight_tree,
    purify_corporate_jargon,
)

clean = purify_corporate_jargon("We must leverage synergies to move the needle.")
tree = build_foresight_tree("Migrate to zero-trust auth", depth=2)
```

## MCP Server Configuration

`prometheus-doppelganger-stylometry` ships a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing: `verify_author_stylometry`, `build_foresight_tree`, `purify_corporate_jargon`, `check_license_status`.

```json
{
  "mcpServers": {
    "prometheus-doppelganger-stylometry": {
      "command": "prometheus-doppelganger-stylometry-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) for full terms.
