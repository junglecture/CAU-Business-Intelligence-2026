# Models and comparison scope

| Model | Strength | Limitation |
| --- | --- | --- |
| Logistic Regression | Simple linear baseline | Limited nonlinear interactions |
| Decision Tree | Understandable split structure | Single-tree instability |
| Random Forest | Combines multiple trees | More complex than a single tree |
| LightGBM | Sequential error correction and nonlinear interactions | Sensitive to settings and time shifts |
| LightGBM (without history features) | Measures incremental predictive value of history features | Not a causal experiment |

Extra model settings: Decision Tree max_depth=10, min_samples_leaf=50;
Random Forest 120 trees, max_depth=18, min_samples_leaf=30, random_state=42.
LightGBM uses 300 trees, learning_rate=0.05, num_leaves=31,
min_child_samples=100, reg_lambda=1, random_state=42.
The ablation removes recent_same_type_zip, recent_same_type_nearby,
open_same_type_zip and keeps the other inputs and LightGBM configuration.

Overall validation AP favors LightGBM, heating AP and weekly combined top-50
hits favor Random Forest. These fixed-setting comparisons are not a broad
hyperparameter search. See README for validation numbers and evaluation_handoff.md
for ranking definitions. Final test scoring, team scenario selection, cross-machine
reproduction and the demo video remain pending.
