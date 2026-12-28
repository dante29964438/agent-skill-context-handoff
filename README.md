# Agent Skill: Context Handoff

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blue.svg)](SKILL.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](scripts/handoff_check.py)
[![Tests passing](https://img.shields.io/badge/Tests-passing-brightgreen.svg)](tests/test_handoff_check.py)
[![GitHub stars](https://img.shields.io/github/stars/dante29964438/agent-skill-context-handoff)](https://github.com/dante29964438/agent-skill-context-handoff/stargazers)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/dante29964438/agent-skill-context-handoff/pulls)

An agent skill for summarizing long-running work into a **resumable
handoff** — goal, status, what is done, decisions and why, open questions,
ordered next steps, artifacts, risks, and verification — so a fresh agent
or human can continue without re-reading the whole conversation.

A summary tells you what happened. A handoff tells the next agent what to
do. This skill keeps the two apart, and ships a dependency-free validator
that rejects handoffs which would strand their reader: unfinished work
with no next step, a blocked status that never names the blocker, "done"
with no verification, or vague pointers like "as discussed".

## How to use this skill

📖 **Start with the detailed usage guide: [docs/USAGE.md](docs/USAGE.md)** —
it covers how to load the skill into an agent, a copy-paste example request,
every handoff field, the validator's options, troubleshooting, and
limitations.

Quick start:

```bash
# Validate the worked example (strict mode also rejects vague phrases)
python3 scripts/handoff_check.py validate --strict examples/handoff.json

# Render it as readable Markdown
python3 scripts/handoff_check.py render examples/handoff.json

# Run the tests
python3 -m unittest discover -s tests -v
```

## Repository layout

| Path | What it is |
| --- | --- |
| `SKILL.md` | The skill itself: frontmatter plus step-by-step instructions for an agent |
| `docs/USAGE.md` | Detailed usage guide for first-time visitors |
| `scripts/handoff_check.py` | Dependency-free validator and Markdown renderer (Python 3.9+) |
| `examples/handoff.json` | A worked example handoff |
| `examples/README.md` | Why the example works, and what a weak handoff looks like |
| `tests/test_handoff_check.py` | Unit tests for the validator and renderer |
| `LICENSE` | MIT license |

## Who this helps

Anyone running agents on work that outlives one session: delegating to
subagents, pausing overnight, handing a task to a teammate, or surviving a
context-window limit without losing decisions, blockers, and next steps.
