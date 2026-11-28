---
description: Start a Kaggle competition - recon of rules, metric and data, research of what works, and a written COMP_PLAN.md
argument-hint: <competition URL or slug>
---

Competition: $ARGUMENTS

Use the `winning-kaggle-competitions` skill for everything below.

1. **Check access.** Run `kaggle competitions list -s <slug>`.
   - If it fails with an auth error: tell the user to create a token at kaggle.com → Settings → API → "Create New Token" and save it as `~/.kaggle/kaggle.json`, then continue with browser-only recon.
   - Never accept the competition rules for the user. If they have not joined, ask them to click "Join Competition" themselves.
2. **Recon and research in parallel.** Dispatch these subagents in one message:
   - `comp-analyst` with the competition URL: fills the COMP_PLAN.md slots from the competition pages, with quotes.
   - `solution-researcher` with scope "this competition": discussions, host clarifications, top notebooks.
   - `solution-researcher` with scope "past similar competitions": winning write-ups.
3. **Data.** If the user has joined and the CLI works: `kaggle competitions download -c <slug> -p data/`, unzip, then profile it (sizes, target distribution, groups, time order, train/test differences).
4. **Write the files** in the current folder:
   - `COMP_PLAN.md`, every slot filled or marked UNKNOWN with the place to ask.
   - `.kaggle-comp.json`.
   - `experiments.csv` with the header `date,exp_id,git_sha,seed,cv,cv_std,lb_public,notes`.
   - A `.gitignore` entry for `data/`.
5. **Report to the user:**
   - the CV plan;
   - the top 5 of the experiment queue with GPU-hour estimates;
   - every UNKNOWN;
   - anything that would cost money, so the user can approve it.
