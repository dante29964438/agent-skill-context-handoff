---
name: context-handoff
description: Summarize long-running work into a resumable handoff that a fresh agent or human can pick up without re-reading the whole conversation. Use when a session is ending, context is running low, work is being delegated, or a task will resume later or with someone else.
---

# Context handoff

A summary tells you what happened. A handoff tells the next agent what to do.
This skill produces a small, structured handoff — goal, status, what is done,
decisions and why, open questions, ordered next steps, artifacts, risks, and
verification — and validates it so nothing essential is left implicit.

## When to use this skill

- A long session is ending or its context window is nearly full.
- Work is delegated to another agent, a subagent, or a human.
- A task is paused and will resume hours or days later.
- You are reporting status on work someone else must continue.

Do not use it as a substitute for doing the work, and do not write a handoff
for a task that is already fully finished and verified — a short completion
report is enough there.

## Workflow

1. **State the goal in one sentence.** The outcome, not the activity:
   "Migrate the billing export to JSON", not "worked on the exporter".
2. **Pick an honest status:** `in_progress`, `blocked`, `paused`, or `done`.
   "Almost done" is not a status; say what remains instead.
3. **List what is actually done.** Only work that exists and can be pointed
   to. Partial work goes in `done` with its limits stated, or in
   `next_steps` — never silently upgraded to finished.
4. **Record decisions with their reasons.** The next agent's most expensive
   mistake is re-deciding something already settled, or undoing a choice
   whose reason it never saw. Format: "Chose X because Y".
5. **Name open questions and blockers explicitly.** If blocked, the blocker
   is a question someone must answer or an input someone must supply. Say
   who or what you are waiting on.
6. **Write next steps in order, each one actionable.** A step the reader can
   start without asking a question: verb, object, and where. The first step
   matters most — it is where work resumes.
7. **List artifacts with paths and purposes.** Files, branches, drafts,
   dashboards. A path without a purpose forces the reader to open everything.
8. **Name risks.** What could go wrong, what is unverified, what might have
   changed since you last looked.
9. **State verification.** How you know the done items are correct: tests
   run, output diffed, page re-read. If something was not verified, say so
   here rather than omitting it.
10. **Validate and render.** Save the handoff as JSON and run
    `scripts/handoff_check.py validate handoff.json` (add `--strict` to
    reject vague phrases), then `render` it to Markdown for humans.

## Rules

- **No vague pointers.** "As discussed", "see above", and "etc." are useless
  to a reader who was not there. Write the fact itself.
- **No invented progress.** If a step was started but not finished, it is
  not done. If a result was assumed rather than checked, it belongs in
  `risks`, not `verification`.
- **Copy identifiers exactly.** File paths, branch names, ticket IDs, and
  URLs are copied character for character, never reconstructed from memory.
- **Keep secrets out.** A handoff is meant to travel. Never include tokens,
  passwords, private keys, or personal data; refer to where a credential is
  stored instead of copying it.
- **One handoff, one goal.** If two unrelated efforts are in flight, write
  two handoffs so each can be resumed independently.
- **Date anything time-sensitive.** "Waiting on a reply" decays; "waiting
  on a reply since Monday" tells the reader when to follow up.

## Output

A validated JSON handoff (see `examples/handoff.json`) plus its rendered
Markdown form. The reader should be able to start the first next step within
a minute of opening it, without asking what happened before.
