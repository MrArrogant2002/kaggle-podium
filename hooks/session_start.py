"""SessionStart hook: in a Kaggle competition folder, brief Claude on where things stand.

Silent unless the session's folder has a .kaggle-comp.json written by /kaggle-start.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def to_float(value: str | None) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


def summarize(cwd: Path, now: datetime) -> str | None:
    comp_path = cwd / ".kaggle-comp.json"
    if not comp_path.is_file():
        return None
    try:
        comp: dict[str, Any] = json.loads(comp_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return f"kaggle-podium: .kaggle-comp.json could not be read ({exc}); fix it or re-run /kaggle-start."

    lines = [
        (
            f"kaggle-podium: this folder is the Kaggle competition '{comp.get('slug', '?')}'. "
            "Use the winning-kaggle-competitions skill; read COMP_PLAN.md before advising."
        )
    ]
    deadline = comp.get("deadline")
    if isinstance(deadline, str):
        try:
            end = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            days = (end - now).total_seconds() / 86400
            lines.append(
                f"Final deadline {deadline}: {days:.1f} days left."
                if days > 0
                else f"Final deadline {deadline} has passed."
            )
        except ValueError:
            lines.append(f"Deadline '{deadline}' is not ISO 8601; fix .kaggle-comp.json.")

    rows: list[dict[str, str]] = []
    try:
        with (cwd / "experiments.csv").open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    except OSError:
        pass
    scored = [r for r in rows if to_float(r.get("cv")) is not None]
    if scored:
        higher = comp.get("higher_is_better", True) is not False
        best = (max if higher else min)(scored, key=lambda r: to_float(r.get("cv")) or 0.0)
        lines.append(
            f"{len(rows)} experiments logged. Best CV {best.get('cv')} "
            f"(exp {best.get('exp_id')}, public LB {best.get('lb_public') or 'not submitted'})."
        )
        pairs = sum(1 for r in scored if to_float(r.get("lb_public")) is not None)
        lines.append(
            f"{pairs} experiments have both CV and public LB for checking CV-LB agreement."
        )
    else:
        lines.append("No scored experiments in experiments.csv yet.")
    return " ".join(lines)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}
    text = summarize(Path(payload.get("cwd") or "."), datetime.now(timezone.utc))
    if text:
        sys.stdout.write(
            json.dumps(
                {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
