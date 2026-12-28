#!/usr/bin/env python3
"""Validate and render a context handoff for an AI agent.

A handoff is a small JSON document that lets a fresh agent (or a human)
resume long-running work without re-reading the whole conversation.
This tool checks that the handoff is complete and honest, and can render
it as readable Markdown.

Usage:
    python3 scripts/handoff_check.py validate examples/handoff.json
    python3 scripts/handoff_check.py render examples/handoff.json
    python3 scripts/handoff_check.py validate --strict handoff.json

Exit codes: 0 = valid, 1 = validation errors, 2 = unreadable input.
Only the Python standard library is used (Python 3.9+).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED_FIELDS = {
    "goal": str,
    "status": str,
    "done": list,
    "decisions": list,
    "open_questions": list,
    "next_steps": list,
    "artifacts": list,
    "risks": list,
    "verification": list,
}
VALID_STATUSES = {"in_progress", "blocked", "done", "paused"}
# Phrases that usually mean the writer summarized instead of handing off.
VAGUE_PHRASES = ("as discussed", "see above", "etc.", "and so on", "stuff")


def validate(handoff: dict, strict: bool = False) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a handoff dict."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(handoff, dict):
        return ["handoff must be a JSON object"], warnings

    for field, kind in REQUIRED_FIELDS.items():
        if field not in handoff:
            errors.append(f"missing required field: {field}")
        elif not isinstance(handoff[field], kind):
            errors.append(f"field {field} must be a {kind.__name__}")

    if errors:
        return errors, warnings

    if not handoff["goal"].strip():
        errors.append("goal must not be empty")
    if handoff["status"] not in VALID_STATUSES:
        errors.append(
            f"status must be one of {sorted(VALID_STATUSES)}, got {handoff['status']!r}"
        )

    # An unfinished handoff with no next step is a dead end for the reader.
    if handoff["status"] in {"in_progress", "blocked", "paused"} and not handoff["next_steps"]:
        errors.append(f"status is {handoff['status']} but next_steps is empty")
    if handoff["status"] == "blocked" and not handoff["open_questions"]:
        errors.append("status is blocked but open_questions is empty: say what blocks you")
    if handoff["status"] == "done" and not handoff["verification"]:
        errors.append("status is done but verification is empty: say how you know")

    for field in ("done", "decisions", "open_questions", "next_steps", "risks", "verification"):
        for i, item in enumerate(handoff[field]):
            if not isinstance(item, str) or not item.strip():
                errors.append(f"{field}[{i}] must be a non-empty string")
                continue
            lowered = item.lower()
            for phrase in VAGUE_PHRASES:
                if phrase in lowered:
                    msg = f"{field}[{i}] contains vague phrase {phrase!r}: be explicit"
                    (errors if strict else warnings).append(msg)

    for i, artifact in enumerate(handoff["artifacts"]):
        if not isinstance(artifact, dict):
            errors.append(f"artifacts[{i}] must be an object with path and purpose")
            continue
        for key in ("path", "purpose"):
            if not str(artifact.get(key, "")).strip():
                errors.append(f"artifacts[{i}] is missing a non-empty {key!r}")

    if not handoff["done"] and handoff["status"] != "in_progress":
        warnings.append("done is empty: record even partial progress")
    if not handoff["risks"]:
        warnings.append("risks is empty: name at least one thing that could go wrong")

    return errors, warnings


def render(handoff: dict) -> str:
    """Render a validated handoff as Markdown."""
    lines = [
        "# Context handoff",
        "",
        f"**Goal:** {handoff['goal']}",
        f"**Status:** {handoff['status']}",
        "",
    ]
    sections = [
        ("Done so far", handoff["done"]),
        ("Decisions (and why)", handoff["decisions"]),
        ("Open questions / blockers", handoff["open_questions"]),
        ("Next steps, in order", handoff["next_steps"]),
        ("Risks", handoff["risks"]),
        ("Verification", handoff["verification"]),
    ]
    for title, items in sections:
        lines.append(f"## {title}")
        lines.extend(f"- {item}" for item in items) if items else lines.append("- (none)")
        lines.append("")
    lines.append("## Artifacts")
    if handoff["artifacts"]:
        lines.extend(
            f"- `{a['path']}` — {a['purpose']}" for a in handoff["artifacts"]
        )
    else:
        lines.append("- (none)")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "render"):
        p = sub.add_parser(name)
        p.add_argument("file", help="path to the handoff JSON file")
        p.add_argument("--strict", action="store_true",
                       help="treat vague phrases as errors instead of warnings")
    args = parser.parse_args(argv)

    try:
        handoff = json.loads(Path(args.file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate(handoff, strict=args.strict)
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    if args.command == "render":
        print(render(handoff))
    else:
        print(f"OK: {args.file} is a valid handoff ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
