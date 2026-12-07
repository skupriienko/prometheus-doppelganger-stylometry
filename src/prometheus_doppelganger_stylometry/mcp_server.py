"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for prometheus-doppelganger-stylometry."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    build_foresight_tree,
    purify_corporate_jargon,
    verify_author_stylometry,
)
from .license_guard import check_license_status

MCP_PROTOCOL_VERSION = "2026-07-28"
SERVER_NAME = "prometheus-doppelganger-stylometry-mcp"
SERVER_VERSION = "0.1.0"
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024  # 4 MiB payload guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "verify_author_stylometry",
        "description": "Compute stylometric fingerprint, AI-slop score, and baseline divergence.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "baseline_text": {"type": "string"},
                "max_divergence": {"type": "number"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "build_foresight_tree",
        "description": "Generate 2nd/3rd-order consequence foresight tree for an action.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string"},
                "max_order": {"type": "integer"},
            },
            "required": ["action"],
        },
    },
    {
        "name": "purify_corporate_jargon",
        "description": "Strip corporate jargon and cliches, returning plain-English rewrite.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "check_license_status",
        "description": "Inspect OSS Apache-2.0 license status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_response(data: dict[str, Any], is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data, sort_keys=True)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "verify_author_stylometry":
        text = arguments.get("text")
        if not isinstance(text, str):
            return _tool_text_response({"error": "'text' string required"}, is_error=True)
        baseline = arguments.get("baseline_text")
        if baseline is not None and not isinstance(baseline, str):
            return _tool_text_response({"error": "'baseline_text' must be string"}, is_error=True)
        max_div = float(arguments.get("max_divergence", 0.45))
        rep = verify_author_stylometry(text, baseline_text=baseline, max_divergence=max_div)
        return _tool_text_response(rep.to_dict())

    if name == "build_foresight_tree":
        action = arguments.get("action")
        if not isinstance(action, str):
            return _tool_text_response({"error": "'action' string required"}, is_error=True)
        max_order = int(arguments.get("max_order", 3))
        try:
            tree = build_foresight_tree(action, max_order=max_order)
            return _tool_text_response(tree.to_dict())
        except ValueError as exc:
            return _tool_text_response({"error": str(exc)}, is_error=True)

    if name == "purify_corporate_jargon":
        text = arguments.get("text")
        if not isinstance(text, str):
            return _tool_text_response({"error": "'text' string required"}, is_error=True)
        pur = purify_corporate_jargon(text)
        return _tool_text_response(pur.to_dict())

    if name == "check_license_status":
        return _tool_text_response(check_license_status().to_dict())

    raise KeyError(name)


def handle_raw_line(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line with a 4 MiB payload guard."""
    encoded_len = len(raw_line.encode("utf-8"))
    if encoded_len > MAX_PAYLOAD_BYTES:
        return _jsonrpc_error(
            None,
            -32600,
            f"Payload exceeds 4 MiB limit ({encoded_len} bytes > {MAX_PAYLOAD_BYTES})",
        )
    try:
        req = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}
    if not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Missing method name")

    if req_id is None and method.startswith("notifications/"):
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "params must be an object")
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid tool name or arguments")
        try:
            res = _dispatch_tool(tool_name, arguments)
            return _jsonrpc_result(req_id, res)
        except KeyError:
            return _jsonrpc_error(req_id, -32602, f"Unknown tool: {tool_name}")

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Run blocking stdio JSON-RPC 2.0 loop."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        stripped = line.strip()
        if not stripped:
            continue
        response = handle_raw_line(stripped)
        if response is not None:
            out_stream.write(json.dumps(response, separators=(",", ":")) + "\n")
            out_stream.flush()
    return 0


def main() -> int:
    """MCP server entrypoint."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
