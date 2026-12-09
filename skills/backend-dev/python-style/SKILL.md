---
name: python-style
description: Checks Python files for style problems. Use it on every Python file you changed, before you report back.
---

# Python style

Run the script on the files you changed:

    bash scripts/check_style.sh path/to/file.py another.py

It runs `ruff check` when ruff is installed. Otherwise it only checks that the files compile and says so. Fix everything it reports. Do not silence a warning to make the script pass.
