# Code Competitions: Making a Submission Score

In a code competition Kaggle reruns your notebook on the hidden test set, offline, within a time limit. The interactive `test.csv` is often a few rows, so a notebook that works interactively can still fail or time out at scoring.

## Checklist before the first submission

1. **Output file name and format** copied from the Evaluation page (`submission.parquet` ≠ `submission.csv`). Columns, dtypes, one row per test id, labels only from the allowed set.
2. **Internet off.** Everything the notebook needs is attached as an input:
   - Python packages: build a wheels dataset (`pip download <pkg> -d wheels --python-version 3.11 --only-binary=:all:` matching the Kaggle image's Python), then in the notebook `pip install --no-index --find-links /kaggle/input/<wheels-dataset> <pkg>`.
   - Model weights: `save_pretrained()` to a folder, `kaggle datasets init -p <folder>`, edit `dataset-metadata.json`, `kaggle datasets create -p <folder>` (later `kaggle datasets version -p <folder> -m "..."`). Or publish as a Kaggle Model.
3. **Full-size runtime test.** Time inference on a held-out slice the same size as the hidden test (×1.2 margin for slower scoring hardware). Total must fit the limit on the Code Requirements page, including model loading.
4. **Fail loud, not silent.** Assert row count == test rows and no nulls before writing the file.
5. **Reproducibility.** Seeds set and logged; the notebook version you submit is the one you would hand over if you win.

## Pushing and submitting from the CLI

`kernel-metadata.json` (create with `kaggle kernels init -p <folder>`):

```json
{
  "id": "<username>/<kernel-slug>",
  "title": "<Kernel Title>",
  "code_file": "infer.ipynb",
  "language": "python",
  "kernel_type": "notebook",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": false,
  "competition_sources": ["<comp-slug>"],
  "dataset_sources": ["<username>/<wheels-dataset>", "<username>/<weights-dataset>"],
  "model_sources": []
}
```

```bash
kaggle kernels push -p <folder>              # creates a new version and runs it
kaggle kernels status <username>/<kernel-slug>
kaggle competitions submit <comp-slug> -k <username>/<kernel-slug> -v <version> -f <output-file-name> -m "cv=0.712 deberta+tfidf"
```

## Scoring errors and what they mean

| Error | Usual cause |
|---|---|
| Submission file not found | Wrong output name, or written outside the working directory |
| Notebook threw exception | Code that assumes the small interactive test (fixed sizes, a column seen only there), or a missing offline package |
| Notebook timeout | No full-size runtime test; model loading or tokenisation slower than expected |
| Scoring error | Wrong columns, nulls, duplicate ids, labels outside the allowed set |

## Inside the time limit

- Test-time pseudo-labelling and fitting vectorizers on test text are allowed in most code competitions. Quote the rules to confirm, and count them in the runtime test.
- For LLMs: quantise (4-bit or 8-bit), sort by length to batch efficiently, cap max length to the data's real token lengths.
