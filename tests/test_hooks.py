"""Tests for the kaggle-podium hooks. Run: python -m unittest discover -s tests"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
sys.path.insert(0, str(HOOKS))

import guard_submit
import session_start

COMP = {
    "slug": "name-that-llm",
    "deadline": "2027-01-13T23:59:00Z",
    "higher_is_better": True,
    "daily_limit": 5,
    "type": "code",
    "output_file": "submission.parquet",
}


def run_hook(script: str, payload: dict[str, object]) -> dict[str, object] | None:
    out = subprocess.run(
        [sys.executable, str(HOOKS / script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return json.loads(out) if out.strip() else None


class GuardSubmitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name)
        (self.cwd / ".kaggle-comp.json").write_text(json.dumps(COMP), encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_ignores_other_commands(self) -> None:
        self.assertIsNone(
            guard_submit.decide("kaggle competitions submissions name-that-llm --csv", self.cwd)
        )
        self.assertIsNone(guard_submit.decide("git status", self.cwd))

    def test_denies_without_cv_in_message(self) -> None:
        cmd = 'kaggle competitions submit name-that-llm -k me/infer -v 3 -f submission.parquet -m "deberta"'
        decision, reason = guard_submit.decide(cmd, self.cwd) or ("", "")
        self.assertEqual(decision, "deny")
        self.assertIn("cv=", reason)

    def test_denies_wrong_output_file_in_code_comp(self) -> None:
        cmd = 'kaggle competitions submit name-that-llm -k me/infer -v 3 -f submission.csv -m "cv=0.71"'
        decision, reason = guard_submit.decide(cmd, self.cwd) or ("", "")
        self.assertEqual(decision, "deny")
        self.assertIn("submission.parquet", reason)

    def test_denies_missing_upload_file(self) -> None:
        cmd = 'kaggle c submit playground -f preds.csv -m "cv=0.9"'
        decision, _ = guard_submit.decide(cmd, self.cwd) or ("", "")
        self.assertEqual(decision, "deny")

    def test_asks_for_valid_code_comp_submission(self) -> None:
        cmd = 'kaggle competitions submit name-that-llm -k me/infer -v 3 -f submission.parquet -m "cv=0.712 exp_042"'
        decision, reason = guard_submit.decide(cmd, self.cwd) or ("", "")
        self.assertEqual(decision, "ask")
        self.assertIn("me/infer (version 3)", reason)

    def test_asks_for_existing_upload_file_with_equals_flags(self) -> None:
        (self.cwd / "preds.csv").write_text("id,target\n1,0\n", encoding="utf-8")
        cmd = 'cd x && kaggle competitions submit playground --file=preds.csv --message="cv=0.91 lgbm"'
        decision, _ = guard_submit.decide(cmd, self.cwd) or ("", "")
        self.assertEqual(decision, "ask")

    def test_end_to_end_hook_output(self) -> None:
        payload = {
            "tool_name": "Bash",
            "cwd": str(self.cwd),
            "tool_input": {
                "command": 'kaggle competitions submit name-that-llm -k me/i -v 1 -f submission.parquet -m "x"'
            },
        }
        out = run_hook("guard_submit.py", payload)
        assert out is not None
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")  # type: ignore[index]

    def test_end_to_end_silent_for_other_tools(self) -> None:
        payload = {"tool_name": "Read", "cwd": str(self.cwd), "tool_input": {"file_path": "x"}}
        self.assertIsNone(run_hook("guard_submit.py", payload))

    def test_bad_json_on_stdin_is_ignored(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(HOOKS / "guard_submit.py")],
            input="not json",
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")


class SessionStartTest(unittest.TestCase):
    NOW = datetime(2027, 1, 9, tzinfo=timezone.utc)

    def test_silent_outside_competition_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(session_start.summarize(Path(tmp), self.NOW))

    def test_reports_deadline_and_best_cv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            (cwd / ".kaggle-comp.json").write_text(json.dumps(COMP), encoding="utf-8")
            (cwd / "experiments.csv").write_text(
                "date,exp_id,git_sha,seed,cv,cv_std,lb_public,notes\n"
                "2027-01-01,e1,abc,42,0.65,0.01,0.66,tfidf\n"
                "2027-01-05,e2,def,42,0.712,0.008,0.688,deberta\n"
                "2027-01-06,e3,ghi,42,,,,crashed\n",
                encoding="utf-8",
            )
            text = session_start.summarize(cwd, self.NOW) or ""
            self.assertIn("5.0 days left", text)
            self.assertIn("Best CV 0.712", text)
            self.assertIn("2 experiments have both CV and public LB", text)

    def test_broken_comp_file_reports_instead_of_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            (cwd / ".kaggle-comp.json").write_text("{broken", encoding="utf-8")
            self.assertIn("could not be read", session_start.summarize(cwd, self.NOW) or "")


if __name__ == "__main__":
    unittest.main()
