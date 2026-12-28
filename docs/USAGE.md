# How to use the Context Handoff skill

This guide is for a first-time visitor. It explains what the skill
produces, how to load it into an AI agent, how to ask for a handoff, every
field and option, what the output looks like, and what to do when something
goes wrong.

## What this skill produces

A **handoff**: a small JSON document that lets a fresh agent — or a human —
resume long-running work without re-reading the whole conversation. It
records the goal, the current status, what is done, decisions and their
reasons, open questions or blockers, ordered next steps, the artifacts
produced (with paths), risks, and how the finished parts were verified.

The repository also includes `scripts/handoff_check.py`, a dependency-free
Python tool that **validates** a handoff (rejecting ones that would strand
their reader) and **renders** it as readable Markdown.

## Installing or loading the skill

`SKILL.md` is the skill. It is a Markdown file with YAML frontmatter
(`name` and `description`) followed by step-by-step instructions.

1. Copy `SKILL.md` into wherever your agent loads skills from (for example,
   a `skills/context-handoff/` folder), **keeping the frontmatter intact** —
   agents use the `name` and `description` to decide when the skill applies.
2. If your agent has no skill system, paste the contents of `SKILL.md` into
   its system prompt or project instructions instead. The instructions are
   self-contained.
3. Optionally keep `scripts/handoff_check.py` alongside it so the agent can
   validate what it writes. It needs only Python 3.9+ and the standard
   library; there is nothing to install.

## A copy-paste example request

Give your agent a request like this, adjusting the details:

> Use the context-handoff skill. This session is ending and another agent
> will continue tomorrow. Write a handoff for the billing-export migration
> as JSON, validate it with `scripts/handoff_check.py validate --strict`,
> fix anything it flags, then render it to Markdown and show me both.
> Record decisions with their reasons, name exactly what we are waiting on,
> and do not mark anything done that was not verified.

## Step-by-step workflow

1. **State the goal** in one sentence — the outcome, not the activity.
2. **Pick an honest status**: `in_progress`, `blocked`, `paused`, or `done`.
3. **List what is done** — only work that exists and can be pointed to.
4. **Record decisions with reasons** ("Chose X because Y"), so the next
   agent does not re-decide or undo them.
5. **Name open questions and blockers**, including who or what you are
   waiting on and since when.
6. **Write next steps in order**, each actionable without asking a
   question. The first step is where work resumes.
7. **List artifacts** as `path` + `purpose` pairs.
8. **Name risks**: what could go wrong or is unverified.
9. **State verification**: how you know the done items are correct — or say
   plainly that something was not checked.
10. **Validate, then render**:

    ```bash
    python3 scripts/handoff_check.py validate --strict handoff.json
    python3 scripts/handoff_check.py render handoff.json
    ```

## Handoff fields

| Field | Type | Meaning |
| --- | --- | --- |
| `goal` | string | The outcome, in one sentence. Must not be empty. |
| `status` | string | One of `in_progress`, `blocked`, `paused`, `done`. |
| `done` | list of strings | Work that exists and can be pointed to. |
| `decisions` | list of strings | Choices already made, each with its reason. |
| `open_questions` | list of strings | Blockers and unanswered questions. Required non-empty when `blocked`. |
| `next_steps` | list of strings | Ordered, actionable steps. Required non-empty unless `done`. |
| `artifacts` | list of objects | Each with a non-empty `path` and `purpose`. |
| `risks` | list of strings | What could go wrong or is unverified. |
| `verification` | list of strings | How finished work was checked. Required non-empty when `done`. |

## Validator options

```bash
python3 scripts/handoff_check.py validate [--strict] <file>
python3 scripts/handoff_check.py render   [--strict] <file>
```

| Option | Effect |
| --- | --- |
| `validate` | Check the handoff and report errors and warnings. |
| `render` | Validate, then print the handoff as Markdown. |
| `--strict` | Treat vague phrases ("as discussed", "see above", "etc.", "and so on", "stuff") as errors instead of warnings. |

Exit codes: `0` = valid, `1` = validation errors, `2` = the file could not
be read or is not valid JSON. Warnings are printed to stderr and do not
change the exit code unless `--strict` promotes them.

## What the output looks like

Validating the included example:

```bash
$ python3 scripts/handoff_check.py validate --strict examples/handoff.json
OK: examples/handoff.json is a valid handoff (0 warning(s))
```

Rendering produces Markdown with a title, the goal and status, then a
section per field — "Done so far", "Decisions (and why)", "Open questions /
blockers", "Next steps, in order", "Risks", "Verification", and
"Artifacts" with each path in backticks followed by its purpose. See
`examples/README.md` for why that example works.

## Troubleshooting

- **`status is blocked but open_questions is empty`** — the reader cannot
  unblock you without knowing the blocker. Add the question and who must
  answer it.
- **`status is done but verification is empty`** — say how you know: tests
  run, output compared, page re-read. If it was not checked, the status is
  probably not `done` yet.
- **Vague-phrase warnings** — replace "as discussed" / "etc." with the fact
  itself. The next reader was not in the conversation.
- **Exit code 2** — the path is wrong or the file is not valid JSON. Check
  for trailing commas and unquoted keys; `python3 -m json.tool handoff.json`
  pinpoints syntax errors.
- **The agent writes a summary instead of a handoff** — point it at the
  field table above and ask specifically for ordered `next_steps` and
  decisions with reasons; those are the parts summaries omit.

## Limitations

- The validator checks **structure and honesty signals**, not truth. It
  cannot tell whether a "done" item really is done — only whether the
  handoff claims verification for it.
- The vague-phrase list is small and English-only; it catches common
  shortcuts, not every form of vagueness.
- A handoff is a snapshot. If the underlying work changes, the handoff goes
  stale; date time-sensitive items and re-issue rather than editing history.
- Keep secrets out: a handoff is meant to travel, so reference where a
  credential is stored instead of copying it.
