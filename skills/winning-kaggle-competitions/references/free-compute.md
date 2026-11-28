# Winning on Free Compute (Kaggle Notebooks + Colab Free)

Quotas change. Read the current numbers from the Kaggle quota bar (notebook editor → Session options) and Colab's runtime info, and write them into COMP_PLAN.md. Typical values to plan with until checked:

| Resource | Typical | Notes |
|---|---|---|
| Kaggle GPU | ~30 h/week, T4×2 or P100 | Resets weekly. Sessions end after 12 h. Commits run in the background. |
| Kaggle TPU | ~20 h/week | Worth it only for code already written for TPU. |
| Colab free | T4, not guaranteed | Disconnects when idle, sessions cut unpredictably. Checkpoint to Drive every epoch. |
| Code-comp scoring run | Limit on the Code Requirements page | Does not use your weekly GPU quota. |

## Budget table (required in COMP_PLAN.md)

```markdown
| Experiment | GPU-h estimate | Where | Running total this week | Fits? |
|---|---|---|---|---|
```

Estimate GPU-hours from a short timed run (for example 200 steps), not from intuition.

## Rules of thumb that save the most hours

- Run ablations on a small proxy (for example deberta-v3-base, one fold, or 20% of the data), then scale only winners to full folds and large models.
- Run Kaggle and Colab in parallel: Kaggle commits (run in the background) for long training, Colab for interactive debugging.
- Use mixed precision (fp16 on T4), gradient checkpointing, and LoRA/QLoRA for models over ~1B parameters.
- Save out-of-fold and test predictions for every finished run so ensembling never needs retraining.
- More teammates (up to the team-size limit, before the merger deadline) each bring their own weekly quota.
