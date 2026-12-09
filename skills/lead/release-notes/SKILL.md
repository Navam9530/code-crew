---
name: release-notes
description: Turns a list of changes into release notes grouped by type. Use it when the final report needs release notes.
---

# Release notes

Run the script with one change per line in the form `type: message`. The types are feat, fix, docs and chore.

    printf 'feat: add login\nfix: crash on empty input\n' | python3 scripts/notes.py

It prints Markdown with a section per type, in the order Features, Fixes, Docs, Chores, and leaves out empty sections. Lines it does not understand are listed at the end under "Unsorted": fix the line and run the script again instead of editing the output.
