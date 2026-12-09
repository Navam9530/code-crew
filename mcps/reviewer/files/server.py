"""Files: a read-only MCP server (stdio) that lets an agent look around a folder.

Set FILES_ROOT to the folder to expose (default: the current folder). It cannot write,
and it refuses paths that lead outside the root. Standard library only.
"""

import json
import os
import re
import sys
from pathlib import Path

NAME = "files"
VERSION = "0.1.0"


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


ROOT = Path(os.environ.get("FILES_ROOT") or ".").resolve()
SKIP = {".git", "node_modules", "__pycache__", ".venv"}


def inside(path: str) -> Path:
    """The path inside ROOT; anything that points outside it is refused."""
    target = (ROOT / path).resolve()
    if target != ROOT and ROOT not in target.parents:
        raise ValueError(f"{path} is outside {ROOT}")
    return target


def list_files(args: dict) -> str:
    folder = inside(args.get("path") or ".")
    entries = sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    names = [
        p.name + ("/" if p.is_dir() else "") for p in entries if p.name not in SKIP
    ]
    return "\n".join(names[: int(args.get("max_entries") or 200)]) or "(empty)"


def read_file(args: dict) -> str:
    target = inside(args["path"])
    limit = int(args.get("max_bytes") or 20000)
    text = target.read_bytes()[:limit].decode("utf-8", errors="replace")
    return text + ("\n... (truncated)" if target.stat().st_size > limit else "")


def search_text(args: dict) -> str:
    pattern = re.compile(args["pattern"], re.IGNORECASE)
    base = inside(args.get("path") or ".")
    limit = int(args.get("max_matches") or 50)
    hits: list[str] = []
    for path in sorted(base.rglob("*")) if base.is_dir() else [base]:
        if (
            path.is_symlink()
            or not path.is_file()
            or SKIP & set(path.relative_to(ROOT).parts)
        ):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for number, line in enumerate(lines, 1):
            if pattern.search(line):
                hits.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()[:200]}")
                if len(hits) >= limit:
                    return "\n".join(hits) + "\n... (limit reached)"
    return "\n".join(hits) or "no matches"


TOOLS = [
    tool(
        "list_files",
        "List the files and folders in a folder (folders end with /).",
        {
            "path": {
                "type": "string",
                "description": "Relative to the root. Default: the root.",
            },
            "max_entries": {"type": "integer"},
        },
    ),
    tool(
        "read_file",
        "Read a text file: the first 20000 bytes, or max_bytes.",
        {"path": {"type": "string"}, "max_bytes": {"type": "integer"}},
        ["path"],
    ),
    tool(
        "search_text",
        "Search the text files under a path for a regular expression, ignoring case. Returns path:line: text.",
        {
            "pattern": {"type": "string"},
            "path": {"type": "string"},
            "max_matches": {"type": "integer"},
        },
        ["pattern"],
    ),
]
FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "search_text": search_text,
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


# ---- the transport: one JSON message per line on stdin and stdout --------------------------------


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            reply = error(None, -32700, "Parse error")
        else:
            if isinstance(message, dict):
                reply = respond(message)
            else:
                reply = error(None, -32600, "Invalid Request")
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


main()
