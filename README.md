# prometheus-doppelganger-stylometry

Zero-dependency Python CLI and MCP (`2026-07-28`) server unifying three authorship-voice and foresight BWI tools under Apache-2.0:

1. **Digital Doppelganger (`#259`)**: Authorial stylometric fingerprint (sentence-length variance, function-word n-grams, type-token lexical richness) & AI-slop divergence verifier.
2. **Prometheus (`#229`)**: 2nd/3rd-order consequence foresight tree builder from action/policy specifications.
3. **Shoshin Reflective Filter (`#224`)**: Corporate-jargon, buzzword, and cliche purifier.

## Quick Start

```bash
PYTHONPATH=src python -m prometheus_doppelganger_stylometry.cli stylometry draft.txt --reference baseline.txt
PYTHONPATH=src python -m prometheus_doppelganger_stylometry.cli foresight "Enforce zero-trust API tokens"
PYTHONPATH=src python -m prometheus_doppelganger_stylometry.cli purify draft.txt
PYTHONPATH=src python -m prometheus_doppelganger_stylometry.mcp_server
```

## License

Apache-2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
