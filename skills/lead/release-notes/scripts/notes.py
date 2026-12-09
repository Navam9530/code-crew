"""Group `type: message` lines from stdin into release notes."""

import sys

SECTIONS = {"feat": "Features", "fix": "Fixes", "docs": "Docs", "chore": "Chores"}


def main() -> None:
    groups: dict[str, list[str]] = {key: [] for key in SECTIONS}
    unsorted: list[str] = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        kind, colon, message = line.partition(":")
        kind = kind.strip().lower()
        if colon and kind in SECTIONS and message.strip():
            groups[kind].append(message.strip())
        else:
            unsorted.append(line)
    out: list[str] = []
    for key, title in SECTIONS.items():
        if groups[key]:
            out += [f"## {title}", *[f"- {message}" for message in groups[key]], ""]
    if unsorted:
        out += ["## Unsorted", *[f"- {line}" for line in unsorted], ""]
    print("\n".join(out).rstrip())


main()
