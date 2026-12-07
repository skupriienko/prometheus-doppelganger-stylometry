"""Integration tests for CLI and MCP 2026-07-28 server."""

from __future__ import annotations

import json
from pathlib import Path

from prometheus_doppelganger_stylometry.cli import main as cli_main
from prometheus_doppelganger_stylometry.mcp_server import (
    MAX_PAYLOAD_BYTES,
    MCP_PROTOCOL_VERSION,
    handle_raw_line,
)


def test_cli_subcommands(tmp_path: Path) -> None:
    draft = tmp_path / "draft.txt"
    draft.write_text("We need to utilize synergy to move the needle.", encoding="utf-8")
    assert cli_main(["stylometry", str(draft), "--reference", str(draft)]) == 0
    assert cli_main(["purify", str(draft)]) == 0
    assert cli_main(["foresight", "Enable strict schema validation", "--orders", "3"]) == 0


def test_mcp_initialize_and_tools_list() -> None:
    init_resp = handle_raw_line(
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    )
    assert init_resp is not None
    assert init_resp["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION

    list_resp = handle_raw_line(
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    )
    assert list_resp is not None
    names = {t["name"] for t in list_resp["result"]["tools"]}
    assert {
        "verify_author_stylometry",
        "build_foresight_tree",
        "purify_corporate_jargon",
        "check_license_status",
    }.issubset(names)


def test_mcp_tools_call_and_4mib_guard() -> None:
    call_resp = handle_raw_line(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "purify_corporate_jargon",
                    "arguments": {"text": "Let us circle back and leverage this."},
                },
            }
        )
    )
    assert call_resp is not None
    assert call_resp["result"]["isError"] is False
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["jargon_hits"] == 2

    err_resp = handle_raw_line("x" * (MAX_PAYLOAD_BYTES + 64))
    assert err_resp is not None
    assert err_resp["error"]["code"] == -32600


def test_mcp_unknown_tool_returns_error() -> None:
    resp = handle_raw_line(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "unknown_tool", "arguments": {}},
            }
        )
    )
    assert resp is not None
    assert resp["error"]["code"] == -32602


def test_mcp_ping() -> None:
    resp = handle_raw_line(json.dumps({"jsonrpc": "2.0", "id": 5, "method": "ping"}))
    assert resp is not None
    assert resp["result"] == {}
