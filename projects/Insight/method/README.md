# Method: labelling and evaluation

Method part of Buzz vs Intent, by 짠티마이타잉 (Method Lead).

## What it does
- Labels each YouTube comment as hype, intent, friction or post-visit with an LLM, 20 comments per call.
- Builds a place-by-language panel: intent share in period 1 (before 2026-01-01) and post-visit comments in period 2. A cell needs at least 20 comments.
- Evaluates the labels (macro-F1 and Cohen's kappa against 400 hand-labelled comments) and the ranking (Spearman and Precision@10 with bootstrap intervals, Poisson regression with volume control, overlap of per-language top-10 lists).

## Files
- `method_pipeline.py`: labelling, panel, ranking and evaluation.
- `friction.py`: stricter friction rule. It re-labels only the friction column with a tighter definition and rebuilds the panel and friction map. Hype, intent and post-visit labels are kept from the first run, so the ranking and regression results do not change.

## Result on the 400 hand labels
Macro-F1 0.684 (hype 0.84, intent 0.60, friction 0.65, post-visit 0.65 by label).

Stricter friction rule (`friction.py`): friction precision 0.56 → 0.69, recall 0.78 → 0.61, F1 0.651 → 0.647; macro-F1 stays 0.68. The rule was tuned on errors from the same 400 labels, so its score is optimistic. We keep it because the friction map warns visitors, where a false warning costs more than a missed one.

## How to run (Google Colab)
```python
import getpass, anthropic, pandas as pd
from method_pipeline import *
client = anthropic.Anthropic(api_key=getpass.getpass("API key: "))
df = load_comments("comments_full.csv", ["en", "ko", "zh", "ja", "vi"])
labelled = label_comments(df, client, "claude-haiku-5-5", checkpoint="labels_checkpoint.csv")
result = analyse(labelled, "2026-01-01", "out")
print(gold_report(labelled, pd.read_csv("hand-labelled.csv")))
```

Stricter friction rule, on top of the labelled file:
```python
from friction import *
merged, result = relabel_friction(labelled, client, "claude-haiku-5-5", "out_v2")
compare(labelled, pd.read_csv("hand-labelled.csv"), client, "claude-haiku-5-5")
```

Needs `pip install anthropic statsmodels`. The API key is typed at run time and is never stored. The comment data is not in this repository.

`run_hybrid` (LLM plus a small classifier) is also in `method_pipeline.py`. It was tested and not used for the final results (macro-F1 0.53).
