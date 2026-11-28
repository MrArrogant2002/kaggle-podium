# Researching a Kaggle Competition

Goal: a technique table where every row links to its evidence. Research in this order: the cheapest, most current signal comes first.

## 1. This competition's own forum and code

| What | How (Claude Code) | How (browser only) |
|---|---|---|
| Top public notebooks | `kaggle kernels list --competition <slug> --sort-by voteCount --page-size 20`, then `kaggle kernels pull <owner>/<slug> -p research/nb/<slug>` | Code tab → sort by "Most Votes" |
| High-scoring notebooks | `--sort-by scoreDescending` | Code tab → sort by "Best Score" |
| Discussions | Chrome tab: `https://www.kaggle.com/competitions/<slug>/discussion?sort=votes` | same |
| Host clarifications | Discussion posts with the "Competition Host" badge; also Rules → any update notes | same |

Read each pulled notebook's CV method before trusting its LB score: a random split on grouped data makes both numbers meaningless.

Record from discussions: data quirks and leaks reported *and confirmed by the host*, rule clarifications, CV↔LB experiences, what top-LB people hint they use.

## 2. Winning solutions of similar past competitions

Similar = same data modality and the same metric or task shape (for example "AI-text attribution", "tabular binary with AUC", "time-series forecasting with grouped series").

- Search: `site:kaggle.com "1st place solution" <task words>` and `"2nd place" OR "3rd place"`; most write-ups live in each competition's Discussion tab.
- Index: the "Kaggle solutions" collection at `https://kaggle.farid.one/` lists write-ups per past competition.
- Read the top 3–5 write-ups for each of the 2–3 most similar competitions. Extract what moved their CV, not the full pipeline.

## 3. Papers (only when the task is research-like)

arXiv / Papers with Code for the exact task name. Use only methods that fit the runtime and compute limits in COMP_PLAN.md.

## Using Chrome tabs

- Open one tab per source. Keep the competition discussion tab open for re-checks.
- Kaggle pages render with JavaScript: read with the page-text tool after the page loads, not raw HTML.
- When a page needs sign-in (for example joining the competition or accepting rules), ask the user to do it; never accept the rules on their behalf.

## Output: add to COMP_PLAN.md

```markdown
## Research findings (as of <date>)
| Technique | Evidence (link) | Claimed gain | Cost (GPU-h) | Fits our limits? |
|---|---|---|---|---|
```

Claimed gains are what the source says; mark them `unverified` until our own CV confirms them.
