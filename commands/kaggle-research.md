---
description: Refresh research for the current Kaggle competition - new discussions, notebooks and host clarifications since the last check
argument-hint: [optional focus, e.g. "pseudo-labelling" or "CV split"]
---

Focus: $ARGUMENTS

Use the `winning-kaggle-competitions` skill.

1. Read `COMP_PLAN.md` and `.kaggle-comp.json` in the current folder, and note the "Research findings (as of <date>)" date. If neither file exists, tell the user to run `/kaggle-start <url>` first and stop.
2. Dispatch the `solution-researcher` subagent with scope "this competition, changes since <date>", plus the focus above if one was given.
3. Merge its findings into the research table in `COMP_PLAN.md`, update the date, and re-rank the experiment queue.
4. Tell the user what changed: new host clarifications first (they can change the rules), then techniques that are new, ranked by expected gain per GPU-hour.
