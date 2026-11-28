---
description: Show standing in the current Kaggle competition - rank, CV vs LB, slots, deadline and what to do next
---

Use the `winning-kaggle-competitions` skill. Read `.kaggle-comp.json`, `COMP_PLAN.md` and `experiments.csv` in the current folder.

1. Run `kaggle competitions leaderboard <slug> -s` and `kaggle competitions submissions <slug> --csv`.
2. Report:
   - days left until the deadline, and until the team-merger deadline;
   - the user's rank, and the score gap to the last prize place;
   - today's slots used and left;
   - the best CV, and the best public LB.
3. **CV against LB.** Build a table of every experiment with both scores. When there are 3 or more pairs:
   - compute their correlation;
   - say whether CV is tracking LB;
   - if it is not, the next step is fixing CV, not new models.
4. **Next steps.** Recommend the next 1–3 experiments from the queue in COMP_PLAN.md that fit the remaining GPU quota and time. In the last week, say which two submissions to select as finals and why, picking by CV and robustness, never by public LB alone.
