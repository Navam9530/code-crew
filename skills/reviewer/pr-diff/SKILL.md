---
name: pr-diff
description: Fetches the diff of a GitHub pull request. Use it when you review a pull request and need the exact changes.
---

# Pull request diff

    bash scripts/pr_diff.sh OWNER/REPO NUMBER

Prints the unified diff of the pull request. It needs the environment variable `GITHUB_TOKEN`; if the script says it is not set, tell the user instead of trying to work around it. Review the diff in pieces if it is long.
