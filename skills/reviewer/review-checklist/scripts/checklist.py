"""Print the review questions for the areas named on the command line."""

import sys

CHECKLISTS = {
    "api": [
        "Is every input validated, and is the error message useful?",
        "Does a change to a response keep old clients working?",
        "Are status codes and error shapes the same as in the rest of the API?",
    ],
    "ui": [
        "Are empty, loading and error states handled?",
        "Can it be used with the keyboard only?",
        "Does it reuse existing components?",
    ],
    "data": [
        "Is a migration needed, and can it run twice without harm?",
        "Are queries bounded (limits, indexes)?",
        "Is anything deleted that cannot be restored?",
    ],
    "security": [
        "Is any user input put into a path, a command or a query without checking?",
        "Could a secret end up in a log, a message or a file?",
        "Is a permission checked on the server, not only in the UI?",
    ],
    "tests": [
        "Is there a test that fails without the change?",
        "Are edge and failure cases covered, not only the happy path?",
        "Does a test depend on time, order or the network?",
    ],
}

areas = sys.argv[1:] or sorted(CHECKLISTS)
for area in areas:
    if area not in CHECKLISTS:
        print(
            f"unknown area: {area} (choose from {', '.join(sorted(CHECKLISTS))})",
            file=sys.stderr,
        )
        continue
    print(f"## {area}")
    for number, question in enumerate(CHECKLISTS[area], 1):
        print(f"{number}. {question}")
    print()
