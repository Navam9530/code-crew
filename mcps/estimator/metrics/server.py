"""Metrics: a read-only MCP server (streamable HTTP) with size and unfinished-work numbers.

Set METRICS_ROOT to the folder to measure (default: the current folder). Standard library only.
"""

import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

NAME = "metrics"
VERSION = "0.1.0"
PORT = 8731  # the default; the family's args pass --port


def tool(
    name: str,
    description: str,
    properties: dict | None = None,
    required: list[str] | None = None,
) -> dict:
    schema = {
        "type": "object",
        "properties": properties or {},
        "required": required or [],
    }
    return {"name": name, "description": description, "inputSchema": schema}


ROOT = Path(os.environ.get("METRICS_ROOT") or ".").resolve()
SKIP = {".git", "node_modules", "__pycache__", ".venv"}
MARKS = re.compile(r"\b(TODO|FIXME|HACK)\b")


def inside(path: str) -> Path:
    """The path inside ROOT; anything that points outside it is refused."""
    target = (ROOT / path).resolve()
    if target != ROOT and ROOT not in target.parents:
        raise ValueError(f"{path} is outside {ROOT}")
    return target


def text_files(base: Path):
    """Every readable text file under base with its lines, skipping dependencies and caches."""
    for path in sorted(base.rglob("*")) if base.is_dir() else [base]:
        if (
            path.is_symlink()
            or not path.is_file()
            or SKIP & set(path.relative_to(ROOT).parts)
        ):
            continue
        try:
            yield path, path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue


def line_counts(args: dict) -> str:
    totals: dict[str, list[int]] = {}
    for path, lines in text_files(inside(args.get("path") or ".")):
        entry = totals.setdefault(path.suffix or "(no extension)", [0, 0])
        entry[0] += 1
        entry[1] += len(lines)
    if not totals:
        return "no text files"
    ranked = sorted(totals.items(), key=lambda item: -item[1][1])
    rows = [f"{ext}: {files} files, {count} lines" for ext, (files, count) in ranked]
    files = sum(f for f, _ in totals.values())
    count = sum(c for _, c in totals.values())
    return "\n".join([*rows, f"total: {files} files, {count} lines"])


def todo_report(args: dict) -> str:
    hits = [
        f"{path.relative_to(ROOT)}:{number}: {line.strip()[:160]}"
        for path, lines in text_files(inside(args.get("path") or "."))
        for number, line in enumerate(lines, 1)
        if MARKS.search(line)
    ]
    if not hits:
        return "no TODO, FIXME or HACK marks"
    return f"{len(hits)} unfinished marks\n" + "\n".join(hits[:100])


def largest_files(args: dict) -> str:
    found = [
        (path.stat().st_size, path)
        for path, _ in text_files(inside(args.get("path") or "."))
    ]
    top = sorted(found, reverse=True)[: int(args.get("count") or 5)]
    return (
        "\n".join(f"{size} bytes  {path.relative_to(ROOT)}" for size, path in top)
        or "no text files"
    )


AREA = {
    "path": {
        "type": "string",
        "description": "Relative to the root. Default: the root.",
    }
}
TOOLS = [
    tool(
        "line_counts",
        "Files and lines per file type under a path, biggest first.",
        AREA,
    ),
    tool(
        "todo_report",
        "Every TODO, FIXME and HACK under a path, with file and line.",
        AREA,
    ),
    tool(
        "largest_files",
        "The biggest text files under a path.",
        {**AREA, "count": {"type": "integer"}},
    ),
]
FUNCTIONS = {
    "line_counts": line_counts,
    "todo_report": todo_report,
    "largest_files": largest_files,
}

# ---- the protocol: the same in every sample server -----------------------------------------------

SUPPORTED = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


def error(msg_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def respond(message: dict) -> dict | None:
    """The JSON-RPC response to one message, or None when it is a notification."""
    msg_id = message.get("id")
    if msg_id is None:  # notifications/initialized, notifications/cancelled, ...
        return None
    method = message.get("method")
    params = message.get("params") or {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {
            "protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": NAME, "version": VERSION},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        run = FUNCTIONS.get(params.get("name"))
        if run is None:
            return error(msg_id, -32602, f"Unknown tool: {params.get('name')}")
        try:
            text, failed = run(params.get("arguments") or {}), False
        # A tool that fails is a result the model can read, not a crash.
        except Exception as exc:  # noqa: BLE001
            text, failed = f"{type(exc).__name__}: {exc}", True
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return error(msg_id, -32601, f"Method not found: {method}")
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


# ---- the transport: streamable HTTP, POST /mcp answered with JSON --------------------------------


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # no access log
        pass

    def send(self, status: int, body: dict | list | None = None) -> None:
        data = json.dumps(body).encode() if body is not None else b""
        self.send_response(status)
        if body is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        if self.path.split("?")[0] != "/mcp":
            return self.send(404)
        origin = self.headers.get("Origin")
        if origin and not origin.startswith(("http://127.0.0.1", "http://localhost")):
            return self.send(
                403
            )  # a web page on another site must not drive a local server
        try:
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            body = json.loads(raw or b"null")
        except json.JSONDecodeError:
            return self.send(400, error(None, -32700, "Parse error"))
        if isinstance(body, dict):
            reply = respond(body)
        elif isinstance(body, list) and body:  # a batch, which older clients may send
            replies = [
                r for m in body if isinstance(m, dict) and (r := respond(m)) is not None
            ]
            reply = replies or None
        else:
            return self.send(400, error(None, -32600, "Invalid Request"))
        self.send(202 if reply is None else 200, reply)

    def do_GET(self) -> None:  # this server never starts a stream of its own
        self.send_response(405)
        self.send_header("Allow", "POST")
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_DELETE = do_GET  # and has no sessions to end


def main() -> None:
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else PORT
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(
        f"{NAME} MCP server on http://127.0.0.1:{port}/mcp", file=sys.stderr, flush=True
    )
    server.serve_forever()


main()
