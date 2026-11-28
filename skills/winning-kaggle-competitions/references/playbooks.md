# Playbooks by Competition Type

Starting points only. The research table (references/research.md) for *this* competition overrides anything here.

## Tabular

- **CV:** StratifiedKFold for classification; GroupKFold when rows share an entity; adversarial validation to find shifted features.
- **Models:** LightGBM, XGBoost and CatBoost, each tuned, plus one neural model (an MLP or a tabular deep-learning model) for diversity.
- **Features:** in-fold target encoding, group-by aggregates, count/frequency encodings, ratios suggested by the domain. Keep only what moves CV.
- **Playground series:** check whether the original dataset that the synthetic data was generated from is allowed, and test adding it.
- **Ensemble:** hill climbing or ridge/logistic stacking on out-of-fold predictions; seed averaging of the final models.

## Time series

- **CV:** forward-chaining splits with a gap equal to the forecast horizon. Never shuffle.
- **Features:** lags and rolling windows computed only from data available at prediction time; calendar and holiday features; per-series statistics.
- **Models:** a global GBDT across series usually beats per-series models. Add a neural model only if the data is large.
- **Watch for:** leakage through features built on the full series, and test periods with different regimes (check them with adversarial validation).

## NLP / LLM

- **Baseline:** TF-IDF (word and char n-grams, without lowercasing when style matters) plus a linear model. Cheap, strong and diverse for ensembling.
- **Encoders:** a DeBERTa-v3 fine-tune (base for ablations, large for finals). Choose max length from the real token-length distribution.
- **Decoder LLMs:** LoRA/QLoRA fine-tunes of 2–9B open models (Qwen, Gemma, Llama families) used as classifiers have won recent text competitions. Check that they fit the runtime limit first.
- **Data:** external or generated data is often the biggest lever. Check the external-data clause and the cost (ask the user before spending), and log how the data was generated for reproducibility.
- **Ensemble:** average probabilities or logits across model families; use distillation when the large model is too slow for the runtime limit.

## Metric-driven decisions (every type)

Derive the decision rule from the metric: thresholds for F1, the prior correction for balanced accuracy, clipping for log loss, rank averaging for AUC. Tune it on out-of-fold predictions, never on the public LB.
