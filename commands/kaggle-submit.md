---
description: Validate and submit to the current Kaggle competition after the user confirms - checks format, CV and today's slots
argument-hint: <submission file> | <username/kernel-slug> <version>
---

Submission: $ARGUMENTS

Use the `winning-kaggle-competitions` skill. Read `.kaggle-comp.json` and `COMP_PLAN.md` in the current folder.

1. **Validate.**
   - **File upload:** check with pandas:
     - columns and dtypes match the Evaluation page or `data/sample_submission.*`;
     - one row per test id, with no duplicates and no nulls;
     - labels come only from the allowed set.
   - **Code competition:**
     - run `kaggle kernels status <kernel>` and confirm that version finished;
     - confirm the notebook writes exactly the `output_file` from `.kaggle-comp.json`;
     - confirm the full-size runtime test in references/code-competitions.md was done.
   - Stop on any failure and report it.
2. **Evidence.** Find this submission's row in `experiments.csv`: its CV, CV std and exp_id. If there is no row, stop and ask the user to log the run first.
3. **Slots.** Run `kaggle competitions submissions <slug> --csv` and count today's submissions in UTC against `daily_limit`.
4. **Ask the user** with AskUserQuestion, showing:
   - what is being submitted;
   - its CV against the current best CV;
   - the slots used and left today;
   - the exact command.

   Submit only on a clear yes.
5. **Submit** with the message containing `cv=<score>` and the exp_id. The plugin's hook blocks submissions without `cv=`.
   - File upload: `kaggle competitions submit <slug> -f <file> -m "cv=<score> <exp_id>"`
   - Code competition: `kaggle competitions submit <slug> -k <kernel> -v <version> -f <output_file> -m "cv=<score> <exp_id>"`
6. **Record the score.** When scoring finishes (`kaggle competitions submissions <slug> --csv`), write `lb_public` into that experiment's row.
