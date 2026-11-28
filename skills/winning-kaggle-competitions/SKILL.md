---
name: winning-kaggle-competitions
description: Use when the user is entering, working on, or trying to win or medal in a Kaggle competition - mentions a Kaggle competition URL or slug, the leaderboard, CV vs LB, daily submissions, final submission selection, a code competition, or says they want prize money or to win "at any cost".
---

# Winning Kaggle Competitions

## Overview

Only the private leaderboard pays. Every decision rests on one of three things: a **quoted rule**, a **CV number**, or a **measured runtime/compute budget**. A guess from memory is none of these.

"At any cost" means maximum effort *inside* the rules. These get a team disqualified, so never do or help with them: a second account, sharing code/data/weights privately outside the team (merge teams before the merger deadline instead), hand-labelling test data, or external data the rules exclude. Also never spend submissions probing the leaderboard to reverse-engineer test labels or the test class mix: it fits the public LB, which pays nothing, and some hosts prohibit it.

## Step 1: Recon → `COMP_PLAN.md`

Read the competition's Overview, Evaluation, Data, Rules and Code Requirements pages (Chrome tabs, or `kaggle competitions` CLI). Write `COMP_PLAN.md` in the project folder with **every** slot below filled. Each value carries its source: a URL plus the quoted clause. A slot you cannot source says `UNKNOWN - ask in <host clarification thread>`, never a guess.

```markdown
# <title> - COMP_PLAN
Slug / URL:
Deadlines (UTC): entry | team merger | final
Prize: amount, places paid
Metric: exact formula, direction, public/private split notes
Submission format: file name, columns, dtypes (copied from the Evaluation page)
Type: file upload | code competition (CPU/GPU hours, internet on/off, output file name)
Limits: submissions/day, final picks, team size
External data & pretrained models: quoted clause + host clarifications
Winner obligations: license, reproducibility, write-up
Data facts: sizes, target distribution, groups, time ordering, train→test shift
CV plan: split, and why it mirrors how test differs from train
Compute budget: table from references/free-compute.md
Money: $0 unless the user approved an amount
Research findings: technique table from Step 2
Experiment queue: ranked by expected gain per GPU-hour
```

Also write `.kaggle-comp.json` (read by the plugin's hooks):

```json
{"slug": "name-that-llm", "deadline": "2027-01-13T23:59:00Z", "metric": "balanced_accuracy",
 "higher_is_better": true, "daily_limit": 5, "type": "code", "output_file": "submission.parquet"}
```

## Step 2: Research what works

Read [references/research.md](references/research.md) and follow it: current discussions, top public notebooks and winning write-ups of similar past competitions, in that order. Every technique you recommend cites the link it came from. "Earlier competitions showed X" without a link is memory, not research.

## Step 3: The CV loop

- The CV split mirrors train→test (groups, time, unseen entities). Run adversarial validation when the shift is unclear.
- Log every run in `experiments.csv`: `date,exp_id,git_sha,seed,cv,cv_std,lb_public,notes`.
- Before deciding between public-LB and CV evidence, check CV↔LB agreement across logged submissions. When they disagree, fix the CV first.
- Stack wins in this order: strong baseline → better single models → diverse models → ensemble on out-of-fold predictions → pseudo-labels or distillation where the rules allow. Playbooks per competition type are in [references/playbooks.md](references/playbooks.md).

## Code competitions

When `Type` is code competition, read [references/code-competitions.md](references/code-competitions.md) before writing the first inference notebook. The output file name, offline installs, attached weights and a full-size runtime test decide whether a submission scores at all.

## Money and compute

- Paid APIs, paid GPUs, paid datasets: state the estimated cost and get the user's explicit yes before spending anything.
- Every experiment in the queue has a GPU-hour estimate and a place to run it (Kaggle or Colab). See [references/free-compute.md](references/free-compute.md).

## Submitting and final picks

- Submit only through `/kaggle-submit`: validate the file against the Evaluation page, show CV and today's slot count, get the user's yes, and put `cv=<score>` in the message.
- Final picks: the best-CV submission plus a robust or diverse one. Never pick by public LB alone.

## Red flags

| Thought | Do instead |
|---|---|
| "The rules probably say…" / "usually Kaggle requires…" | Quote the clause, or write UNKNOWN and ask the host |
| `submission.csv` typed from habit | Copy the file name from the Evaluation page |
| "We'll spend ~$X on API calls" | Ask the user for that budget first |
| "Train 5-fold large model this week" | Put GPU-hours against the quota first |
| "Public LB went up, so it's better" | Compare CV, check CV↔LB agreement |
| "Winning solutions in past comps did X" with no link | Find the write-up, or label it unverified |
