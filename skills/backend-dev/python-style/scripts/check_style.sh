#!/usr/bin/env bash
# Usage: check_style.sh FILE...
# Runs ruff when it is installed; otherwise only checks that the files compile.
set -u
if command -v ruff >/dev/null 2>&1; then
  ruff check "$@"
else
  echo "ruff is not installed: checking syntax only" >&2
  python3 -m py_compile "$@" && echo "syntax ok"
fi
