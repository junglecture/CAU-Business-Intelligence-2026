# Results – test months September–October 2025

Run once with settings locked on August. Lower is better for MAE, RMSE, the daily total error and the size of the bias; higher is better for right stops, Precision@20 and demand covered. Bias: positive = the plan expected too many pickups. \* HGB-Poisson is the robustness check, not the chosen model. Rainy day = at least 1 mm of rain over the open hours (19 of 61 days).

## Table 1. Baseline, model A and model B

| **Prediction** | Baseline | Model A | Model B | HGB A* | HGB B* |
|---|---:|---:|---:|---:|---:|
| MAE (main measure) | 0.721 | 0.716 | 0.663 | 0.714 | 0.660 |
| RMSE | 1.092 | 1.060 | 1.023 | 1.058 | 1.023 |
| MAE, rainy hours | 0.666 | 0.679 | 0.508 | 0.675 | 0.488 |
| MAE, dry hours | 0.732 | 0.724 | 0.695 | 0.722 | 0.696 |
| MAE, 50 busiest stations | 1.147 | 1.130 | 1.039 | 1.129 | 1.033 |
| MAE, other stations | 0.627 | 0.625 | 0.580 | 0.622 | 0.578 |

| **Ranking** | Baseline | Model A | Model B | HGB A* | HGB B* |
|---|---:|---:|---:|---:|---:|
| Right stops of 20, all days | 13.3 | 13.6 | 13.4 | 13.4 | 13.4 |
| Right stops of 20, rainy days | 12.8 | 13.2 | 13.1 | 13.2 | 13.4 |
| Right stops of 20, dry days | 13.5 | 13.8 | 13.6 | 13.5 | 13.5 |
| Precision@20, all days | 0.66 | 0.68 | 0.67 | 0.67 | 0.67 |

| **Task success** | Baseline | Model A | Model B | HGB A* | HGB B* |
|---|---:|---:|---:|---:|---:|
| Demand covered, all days | 90.2 % | 91.2 % | 91.2 % | 90.8 % | 91.0 % |
| Demand covered, rainy days | 88.9 % | 90.0 % | 90.3 % | 89.8 % | 90.4 % |
| Demand covered, dry days | 90.8 % | 91.7 % | 91.5 % | 91.3 % | 91.2 % |
| Daily total error, all days | 970 | 1,026 | 397 | 1,004 | 340 |
| Daily total error, rainy days | 1,417 | 1,573 | 559 | 1,548 | 402 |
| Daily total error, dry days | 768 | 779 | 324 | 758 | 312 |
| Bias per day, all days | +650 | +859 | +168 | +836 | +97 |
| Bias per day, rainy days | +1,166 | +1,436 | +427 | +1,422 | +283 |
| Bias per day, dry days | +417 | +597 | +50 | +571 | +13 |

## Table 2. Weather ablation: the weather signals one by one

Same Random Forest and settings as model A, with one weather signal added at a time. Model B has all three.

| Method | MAE | MAE rainy hours | MAE dry hours | Daily total error | Daily total error, rainy days | Bias per day |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.721 | 0.666 | 0.732 | 970 | 1,417 | +650 |
| Model A (no weather) | 0.716 | 0.679 | 0.724 | 1,026 | 1,573 | +859 |
| A + temperature | 0.672 | 0.597 | 0.688 | 510 | 954 | +211 |
| A + precipitation | 0.697 | 0.519 | 0.733 | 851 | 822 | +708 |
| A + wind | 0.711 | 0.674 | 0.719 | 942 | 1,495 | +749 |
| Model B (all three) | 0.663 | 0.508 | 0.695 | 397 | 559 | +168 |
