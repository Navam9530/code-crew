#!/usr/bin/env bash
# Usage: pr_diff.sh OWNER/REPO NUMBER
# Prints the diff of a pull request. Needs GITHUB_TOKEN in the environment.
set -eu
: "${GITHUB_TOKEN:?GITHUB_TOKEN is not set}"
curl -fsS \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.diff" \
  "https://api.github.com/repos/$1/pulls/$2"
