# Code Crew

A small engineering crew: a tech lead who plans, builds and verifies a change request through three layers of specialists.

A sample family for Protean: 10 agents in 3 layers, and every agent that has sub-agents has at least two. It uses MCP servers, skills and hooks, so it can be used to try out each of them.

## The agents

```text
Tech Lead (lead)
├── Planner (planner)
│   ├── Spec Writer (spec-writer)
│   └── Estimator (estimator)
├── Builder (builder)
│   ├── Backend Developer (backend-dev)
│   └── Frontend Developer (frontend-dev)
└── Quality Lead (quality)
    ├── Reviewer (reviewer)
    └── Tester (tester)
```

## MCP servers

| Agent | Server | Kind | What it does |
| --- | --- | --- | --- |
| Tech Lead | `github` | external | GitHub's own MCP server: issues, pull requests and code. Merging and deleting are switched off, and `search_code` is renamed `find_code`. |
| Estimator | `metrics` | started by Protean, http | Line counts, TODO report and largest files of a folder (Python, streamable HTTP). |
| Reviewer | `files` | started by Protean, stdio | Read-only file browsing under FILES_ROOT (Python, stdio). |

## Skills

| Agent | Skill | What it does |
| --- | --- | --- |
| Tech Lead | `release-notes` | Groups `type: message` lines into release notes (Python). |
| Planner | `plan-template` | The plan template (text only). |
| Backend Developer | `python-style` | Runs ruff, or only compiles when ruff is missing (bash). |
| Frontend Developer | `ui-checklist` | A checklist for finished UI work (text only). |
| Reviewer | `pr-diff` | Fetches a pull request's diff with curl; needs GITHUB_TOKEN (bash). |
| Reviewer | `review-checklist` | Review questions by area (Python). |
| Tester | `boundary-cases` | Edge values of a range or a length limit (Python). |

## Hooks

| Hook | Agent | Event | Command | What it does |
| --- | --- | --- | --- | --- |
| `chat-banner` | Tech Lead | agentStart | `date -u +%FT%TZ >> "${TMPDIR:-/tmp}/code-crew-chats.log"` | No folder: one line in a log file when the tech lead starts, once per chat (shell one-liner). |
| `audit-pre` | Reviewer | preToolUse | `python3 audit.py pre` (in `hooks/reviewer/audit/`) | Logs every tool call before it runs (Python). |
| `audit-post` | Reviewer | postToolUse | `python3 audit.py post` (in `hooks/reviewer/audit/`) | Logs the result of every tool call; shares the folder `audit` with audit-pre. |
| `turn-summary` | Tech Lead | turnEnd | `bash summary.sh` (in `hooks/lead/turn-summary/`) | Keeps a log and a count of finished turns (bash). |
| `slack-ping` | Tech Lead | agentEnd | `node notify.js` (in `hooks/lead/notify/`) | Tells a Slack-style webhook that the tech lead ended, which is the chat ending; needs SLACK_WEBHOOK_URL (Node). |

## What you need installed

- python3: Python 3.10 or newer
- node: Node 18 or newer
- bash: bash
- curl: curl
- ruff: ruff (optional: the style skill falls back to a syntax check)

Nothing is installed for you: the servers and scripts use only the standard library of these tools.

## Values to set

Protean asks for a value for every name the family lists before it can be saved. They stay on your computer and are never published.

| Name | Where | What to put |
| --- | --- | --- |
| `FILES_ROOT` | MCP server `files` (Reviewer) | The folder the reviewer may read, for example `.` or the path of a repository. |
| `Authorization` | header of the `github` MCP server (Tech Lead) | `Bearer <a GitHub token>`. Any text works until GitHub is called. |
| `GITHUB_TOKEN` | skill `pr-diff` (Reviewer) | A GitHub token. Any text works until the skill runs. |
| `SLACK_WEBHOOK_URL` | hook `slack-ping` | A Slack webhook URL. Anything that is not https is only logged. |

## Try it

- Add a --dry-run flag to the export command and make sure it has tests.
- The login form accepts passwords longer than 72 characters and the server then fails. Fix it.

## Files the hooks and servers write

Some scripts write logs or notes next to themselves. Those folders have a `.gitignore`, so they are not published.
