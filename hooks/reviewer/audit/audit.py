"""Appends one line per tool call to audit.jsonl: who called which tool, and how it went.

Run as `python3 audit.py pre` for preToolUse and `python3 audit.py post` for postToolUse.
"""

import json
import sys
import time

phase = sys.argv[1] if len(sys.argv) > 1 else "event"
event = json.load(sys.stdin)
tool = event.get("tool") or {}
row = {
    "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "phase": phase,
    "agent": event.get("agentId"),
    "turn": event.get("turnId"),
    "tool": tool.get("name"),
    "source": tool.get("source"),
}
if phase == "post":
    row |= {"success": event.get("success"), "ms": event.get("durationMs")}
with open("audit.jsonl", "a", encoding="utf-8") as out:
    out.write(json.dumps(row) + "\n")
