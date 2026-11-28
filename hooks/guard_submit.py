"""PreToolUse hook: guard `kaggle competitions submit` commands.

Denies a submission that lacks `cv=<score>` in its message, uses the wrong
output file for the competition in .kaggle-comp.json, or uploads a file that
does not exist. Otherwise asks the user to confirm, because each submission
spends one of a limited number of daily slots.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path
from typing import Any

SUBMIT_RE = re.compile(r"\bkaggle\s+(?:competitions|c)\s+submit\b")
CV_RE = re.compile(r"\bcv=\s*-?\d+(?:\.\d+)?", re.IGNORECASE)
FLAGS = {
    "-m": "message",
    "--message": "message",
    "-f": "file",
    "--file": "file",
    "-k": "kernel",
    "--kernel": "kernel",
    "-v": "version",
    "--version": "version",
}


def parse_submit(command: str) -> dict[str, str] | None:
    """Return the submit command's flags and competition, or None if it is not a submit."""
    match = SUBMIT_RE.search(command)
    if not match:
        return None
    try:
        tokens = shlex.split(command[match.end() :])
    except ValueError:
        tokens = command[match.end() :].split()
    args: dict[str, str] = {}
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in ("&&", "||", ";", "|"):
            break
        key, _, inline = tok.partition("=")
        if key in FLAGS:
            if inline:
                args[FLAGS[key]] = inline
            elif i + 1 < len(tokens):
                args[FLAGS[key]] = tokens[i + 1]
                i += 1
        elif not tok.startswith("-") and "competition" not in args:
            args["competition"] = tok
        i += 1
    return args


def load_comp(cwd: Path) -> dict[str, Any]:
    path = cwd / ".kaggle-comp.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def decide(command: str, cwd: Path) -> tuple[str, str] | None:
    """Return (decision, reason) for a submit command, or None to stay out of the way."""
    args = parse_submit(command)
    if args is None:
        return None
    message = args.get("message", "")
    if not CV_RE.search(message):
        return (
            "deny",
            (
                "Kaggle submission blocked: the -m message must include the CV score, "
                'e.g. -m "cv=0.712 exp_042", so CV can be tracked against LB. Use /kaggle-submit.'
            ),
        )
    comp = load_comp(cwd)
    expected = comp.get("output_file")
    file_arg = args.get("file", "")
    if "kernel" in args:
        if expected and Path(file_arg).name != expected:
            return (
                "deny",
                (
                    f"Kaggle submission blocked: this code competition scores the file "
                    f"'{expected}' (from .kaggle-comp.json) but the command submits '{file_arg or 'nothing'}'."
                ),
            )
    else:
        if not file_arg:
            return ("deny", "Kaggle submission blocked: no -f file given.")
        if not (cwd / file_arg).is_file() and not Path(file_arg).is_file():
            return ("deny", f"Kaggle submission blocked: file '{file_arg}' does not exist.")
    target = args.get("kernel", file_arg)
    if "version" in args:
        target += f" (version {args['version']})"
    comp_name = args.get("competition") or comp.get("slug", "default competition")
    limit = comp.get("daily_limit", "?")
    return (
        "ask",
        (
            f"Kaggle submission to {comp_name}: {target}, message '{message}'. "
            f"This uses one of today's {limit} submission slots. Confirm only if the user approved it."
        ),
    )


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return 0
    command = str(payload.get("tool_input", {}).get("command", ""))
    result = decide(command, Path(payload.get("cwd") or "."))
    if result is None:
        return 0
    decision, reason = result
    sys.stdout.write(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
