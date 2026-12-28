# Worked example

`handoff.json` in this folder is a handoff for a billing-export migration
that is blocked on an answer from the finance team. Notice what makes it
resumable:

- The **goal** is an outcome, not an activity.
- The **status** is `blocked`, and `open_questions` says exactly who is being
  waited on and since when.
- **Decisions** carry their reasons, so the next agent will not flip the
  default format early or change the timestamp convention.
- **Next steps** are ordered and start with the unblocking action.
- **Verification** states what was actually checked (byte-identical CSV),
  and **risks** names what was not (rounding drift between formats).

Validate and render it:

```bash
python3 scripts/handoff_check.py validate --strict examples/handoff.json
python3 scripts/handoff_check.py render examples/handoff.json
```

A weak version of the same handoff would read: "Worked on the exporter as
discussed, mostly done, waiting on finance, etc." Every phrase in that
sentence fails this skill's rules — and `--strict` validation rejects it.
