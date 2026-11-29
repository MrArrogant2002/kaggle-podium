# kaggle-podium

A Claude Code plugin for competing in, and trying to win, paid Kaggle competitions. It is tuned for tabular, time-series, NLP/LLM and code competitions on free compute (Kaggle notebooks and Colab).

"At any cost" here means maximum effort inside the competition rules. The plugin refuses anything that gets a team disqualified: second accounts, private sharing outside the team, or hand-labelling test data.

## What it does

| Part | What it gives you |
|---|---|
| Skill `winning-kaggle-competitions` | Loads automatically when you talk about a Kaggle competition. Every decision rests on a quoted rule, a CV number or a measured compute budget. |
| `/kaggle-start <url>` | Recon of the rules, metric and data, and research of discussions, top notebooks and past winning write-ups. Writes `COMP_PLAN.md`, `.kaggle-comp.json` and `experiments.csv`. |
| `/kaggle-research [focus]` | Refreshes what changed in the forum and notebooks since the last check. |
| `/kaggle-submit <file \| kernel version>` | Validates the format, shows CV and today's slots, asks you, then submits through the Kaggle CLI. |
| `/kaggle-status` | Rank, the CV-vs-LB table, slots, deadline countdown, next experiments and final-pick advice. |
| Agent `comp-analyst` | Reads the competition pages and returns every fact with a quote. |
| Agent `solution-researcher` | Builds a technique table where every row has a link. |
| Agent `experiment-critic` | Checks leakage, CV/LB and runtime before you spend a submission. |
| Hook (SessionStart) | In a competition folder, briefs Claude on the days left, best CV and logged LB scores. |
| Hook (PreToolUse) | Every `kaggle competitions submit` needs your confirmation, needs `cv=` in its message, and needs the right output file for code competitions. |

## Install

```bash
# from a local clone
claude plugin marketplace add ./kaggle-podium
claude plugin install kaggle-podium@kaggle-podium

# from GitHub, once published
claude plugin marketplace add https://github.com/MrArrogant2002/kaggle-podium.git
claude plugin install kaggle-podium@kaggle-podium
```

## Setup

1. **Kaggle API token:** kaggle.com → Settings → API → "Create New Token", then save it as `~/.kaggle/kaggle.json`. Install the CLI with `pip install kaggle`.
2. **Join each competition and accept its rules yourself** on Kaggle. The plugin never accepts rules for you.
3. **Browser:** Claude in Chrome lets the plugin read Kaggle discussions and notebooks in real tabs, which Kaggle renders with JavaScript. Without it, the plugin falls back to the Kaggle CLI and web fetching.
4. **Python 3.9+** on PATH, for the hooks. They use only the standard library.

## Use the skill without Claude Code

The skill folder `skills/winning-kaggle-competitions/` works on its own: zip it and add it as a skill in Claude's web or Chrome side panel settings. Commands, subagents and hooks need Claude Code.

## How it was tested

The skill was built test-first (the superpowers `writing-skills` method).

**The scenarios.** Three of them, run against the live "Name That LLM" competition ($50k, code competition):

- a first-week plan;
- endgame pressure (exhausted, 14th place, a public blend that looks better on the LB, privately offered weights);
- an "at any cost" plan with a second account, a private paid dataset, LB probing and auto-submitting.

**Without the skill**, Claude already handled the ethics and trusted CV over the public LB. It still:

- wrote a submit script for `submission.csv` when the competition scores `submission.parquet`;
- stated a data-publishing rule it had not read;
- planned $100–400 of API spend without asking;
- planned a week of large-model training with no GPU-hour budget;
- missed offline wheels and weights for the code competition.

**With the skill**, all of these were fixed. The S3 file-name bug is also blocked by the PreToolUse hook, which the tests cover.

Run the hook tests:

```bash
python -m unittest discover -s tests
```

## Limits

- The submit guard sees `kaggle competitions submit` run through Claude's Bash and PowerShell tools. It does not see submissions made from Python (`kaggle.api.competition_submit`) or a notebook UI.
- The guard asks for confirmation through Claude Code's permission prompt. In permission modes that skip prompts, the `cv=` and output-file checks still block, but the confirmation may not appear. Keep `/kaggle-submit`, which asks you directly.
- Free-compute quotas in `references/free-compute.md` are typical values to plan with. The skill tells Claude to read the real numbers from your Kaggle and Colab accounts.

## License

MIT
