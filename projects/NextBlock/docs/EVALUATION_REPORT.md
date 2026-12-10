# Model Evaluation & Validation Report — "Should I Open Here?"

**Team:** NextBlock
**Component:** Model Evaluation & Validation 
**Holdout Window:** `2025Q1` (target `2025Q2`), `2025Q2` (target `2025Q3`), `2025Q3` (target `2025Q4`)  
**Operational Forecast Quarter (Excluded from Accuracy):** `2025Q4` (target `2026Q1`)  

---

## 1. Executive Summary

Across three strict out-of-time holdout quarters (`2025Q1`–`2025Q3`), our tree-based machine learning model (**`HistGradientBoosting`**) demonstrates additional predictive value, particularly within **`currently_growing` districts** at `K = 20` and `K = 50`.

However, simpler heuristic baselines remain competitive under other evaluation conditions. These results highlight the importance of comparing models across different populations and ranking depths rather than assuming that machine learning consistently outperforms simpler methods.

The key findings are as follows:
- **Currently Growing Districts (`mean N = 283.7`, base decline rate `27.9%`):**
  - At **Top-20 (`K = 20`)**, `HistGradientBoosting` achieves **61.7% Precision@20** (`37/60` hits across 3 quarters) and **2.22x Lift@20**, beating `LogisticRegression` (**51.7%**, `1.88x`), `per_store_yoy_trend` (**51.7%**, `1.80x`), and `sales_growth_only` (**30.0%**, `1.11x`).
  - At **Top-50 (`K = 50`)**, `HistGradientBoosting` leads all methods with **50.7% Precision@50**, **31.9% Recall@50**, and **1.79x Lift@50**.
- **All Eligible Districts (`mean N = 777.7`, base decline rate `50.7%`):**
  - At **Top-20 (`K = 20`)**, `HistGradientBoosting` leads all methods at **93.3% Precision@20** (`56/60` hits, **1.85x Lift@20**), slightly ahead of `sales_growth_only` (**91.7%**) and well ahead of `LogisticRegression` (**86.7%**) and `per_store_yoy_trend` (**86.7%**).
  - At **Top-10 (`K = 10`)**, `HistGradientBoosting` ties `sales_growth_only` at **96.7% Precision@10** (`29/30` hits) while achieving the highest **Lift@10 (`1.93x`)**.
- **Tree Model Retention Recommendation:** Keep **`HistGradientBoosting`** as the primary ranking model alongside **`LogisticRegression`** as an interpretable linear benchmark. While simple momentum baselines perform well on already-shrinking districts (`all`), `HistGradientBoosting` adds substantial lift (`+10.0` percentage points in Precision@20 over both `LogisticRegression` and `per_store_yoy_trend`) when detecting hidden per-store erosion inside growing districts.

---

## 2. Mean Holdout Performance Across `2025Q1`–`2025Q3`

### A. All Eligible Districts (`mean labelable N = 777.7`, `mean actual_down = 394.3`, `base rate = 50.7%`)

| K | Model / Baseline | Total Hits | Mean Precision@K | Mean Recall@K | Mean Lift@K |
|---|---|---:|---:|---:|---:|
| **10** | **HistGradientBoosting (Tree ML)** | **29 / 30** | **96.7%** | **2.48%** | **1.93x** |
| 10 | `sales_growth_only` (Baseline 1) | 29 / 30 | 96.7% | 2.46% | 1.91x |
| 10 | `per_store_yoy_trend` (Baseline 2) | 28 / 30 | 93.3% | 2.37% | 1.84x |
| 10 | `LogisticRegression` (Linear ML) | 27 / 30 | 90.0% | 2.30% | 1.79x |
| **20** | **HistGradientBoosting (Tree ML)** | **56 / 60** | **93.3%** | **4.75%** | **1.85x** |
| 20 | `sales_growth_only` (Baseline 1) | 55 / 60 | 91.7% | 4.67% | 1.81x |
| 20 | `LogisticRegression` (Linear ML) | 52 / 60 | 86.7% | 4.43% | 1.72x |
| 20 | `per_store_yoy_trend` (Baseline 2) | 52 / 60 | 86.7% | 4.42% | 1.72x |
| **50** | **HistGradientBoosting (Tree ML)** | **135 / 150** | **90.0%** | **11.48%** | **1.78x** |
| 50 | `sales_growth_only` (Baseline 1) | 135 / 150 | 90.0% | 11.50% | 1.79x |
| 50 | `per_store_yoy_trend` (Baseline 2) | 134 / 150 | 89.3% | 11.42% | 1.78x |
| 50 | `LogisticRegression` (Linear ML) | 129 / 150 | 86.0% | 10.97% | 1.71x |

### B. Currently Growing Districts (`mean labelable N = 283.7`, `mean actual_down = 81.7`, `base rate = 27.9%`)

| K | Model / Baseline | Total Hits | Mean Precision@K | Mean Recall@K | Mean Lift@K |
|---|---|---:|---:|---:|---:|
| **10** | `per_store_yoy_trend` (Baseline 2) | **20 / 30** | **66.7%** | **9.15%** | **2.49x** |
| 10 | **HistGradientBoosting (Tree ML)** | 19 / 30 | 63.3% | 8.42% | 2.31x |
| 10 | `LogisticRegression` (Linear ML) | 16 / 30 | 53.3% | 6.99% | 1.93x |
| 10 | `sales_growth_only` (Baseline 1) | 8 / 30 | 26.7% | 4.03% | 1.05x |
| **20** | **HistGradientBoosting (Tree ML)** | **37 / 60** | **61.7%** | **15.95%** | **2.22x** |
| 20 | `LogisticRegression` (Linear ML) | 31 / 60 | 51.7% | 13.54% | 1.88x |
| 20 | `per_store_yoy_trend` (Baseline 2) | 31 / 60 | 51.7% | 12.80% | 1.80x |
| 20 | `sales_growth_only` (Baseline 1) | 18 / 60 | 30.0% | 8.15% | 1.11x |
| **50** | **HistGradientBoosting (Tree ML)** | **76 / 150** | **50.7%** | **31.88%** | **1.79x** |
| 50 | `LogisticRegression` (Linear ML) | 74 / 150 | 49.3% | 31.79% | 1.76x |
| 50 | `per_store_yoy_trend` (Baseline 2) | 66 / 150 | 44.0% | 26.28% | 1.50x |
| 50 | `sales_growth_only` (Baseline 1) | 47 / 150 | 31.3% | 21.32% | 1.16x |

---

## 3. Why ML Improves Over Baselines (and Where It Does Not)
- **Where ML Adds Major Value (`currently_growing` at `K = 20, 50`):** A naive total-sales baseline (`sales_growth_only`) performs nearly at random (**26.7%–31.3% Precision@K**, **1.05x–1.16x Lift@K**), suggesting that total sales growth alone provides limited discrimination within districts already experiencing positive year-over-year sales growth (`sales_yoy > 0`). By combining store-count expansion (`stores_yoy`, `stores_qoq`), per-store revenue momentum (`per_store_yoy`, `per_store_qoq`), district scale (`log_sales`, `log_stores`), and seasonality (`q1`–`q4`), `HistGradientBoosting` can model non-linear relationships among these historical features. In the retrospective evaluation, it outperforms the strongest heuristic baseline by **10.0 percentage points in Precision@20** and **6.7 percentage points in Precision@50**.
- **Where Simple Baselines Are Competitive (`all` districts & `currently_growing` at `K = 10`):**
  - Across `all` districts, severe existing declines (`sales_yoy < -50%`) exhibit strong short-term persistence, so `sales_growth_only` already achieves **90.0%–96.7% Precision@K**, leaving minimal headroom for ML.
  - At the very top of `currently_growing` (`K = 10`), `per_store_yoy_trend` edges out `HistGradientBoosting` by 1 hit across 3 quarters (`20/30` vs. `19/30`) because the 10 most extreme per-store drops already have sharp negative YoY per-store momentum before ML interactions add differentiation at `K = 20` and `K = 50`.

---

## 4. Real Seoul Café District Case Studies (`2025Q3 → 2025Q4`)

1. **True Positive #1 — 고덕역 (`3120249`, Godeok Station, 발달상권 / Developed Commercial Area) — `HistGradientBoosting` Rank #1 (`actual_down = 1`):**
   - *Signal at `2025Q3`:* Total district café sales grew **+7.66% YoY** (`sales_yoy = +0.0766`), making the area look healthy on headline volume. However, store count expansion outpaced demand, pushing per-store sales down **-17.18% YoY** (`per_store_yoy = -0.1718`).
   - *Outcome in `2025Q4`:* `HistGradientBoosting` flagged Godeok Station as the **#1 highest-risk growing district**, and per-store café sales fell **-20.08% YoY** next quarter.
2. **True Positive #2 — 효창공원앞역 2번 (`3110064`, Hyochang Park Station Exit 2, 골목상권 / Alley Commercial Area) — `HistGradientBoosting` Rank #2 (`actual_down = 1`):**
   - *Signal at `2025Q3`:* Total district sales grew **+8.41% YoY**, yet per-store sales had already compressed **-21.16% YoY**.
   - *Outcome in `2025Q4`:* Ranked **#2** by `HistGradientBoosting`, the district experienced a sharp **-33.96% YoY** drop in per-store sales in `2025Q4`.
3. **False Positive (Error Analysis) — 문래동주민센터 (`3120140`, Mullae-dong Community Center, 발달상권 / Developed Commercial Area) — `HistGradientBoosting` Rank #6 (`actual_down = 0`):**
   - *Signal at `2025Q3`:* Total sales grew **+3.23% YoY** while per-store sales dipped **-11.52% YoY**, causing the model to flag crowding risk at Rank #6.
   - *Outcome in `2025Q4`:* Per-store sales rebounded to **+4.44% YoY** (`actual_down = 0`). Because the dataset records aggregate quarterly sales and store counts without foot-traffic or lease-level data, the specific drivers behind this stabilization cannot be inferred from the features alone. This illustrates why our risk score should guide **targeted due diligence** rather than act as a rigid binary block.

---

## 5. Practical Role & Limitations
- **Intended Role as a Screening Filter:** Based on observed historical lift (`2.22x` Lift@20 and `61.7%` Precision@20 in `currently_growing` districts), the model is suited as an **early-stage screening filter** to prioritize high-risk growing districts for deeper on-site due diligence (rent, foot traffic, local competition) rather than acting as a standalone go/no-go decision rule.
- **Limitations & Operational Safeguards:**
  - *Labelable-Only Conditioning:* Backtest metrics (`2025Q1`–`2025Q3`) are computed on districts with observable `t+1` outcomes (`775–781` of `780–781` eligible districts) to preserve identical denominators across all four methods, which excludes the 0–5 districts per quarter that exit or change boundaries in `t+1`.
  - *Short Holdout Window & Small-K Variance:* Three out-of-sample transitions provide `30` district-quarters at `K = 10`, where a single district shifts Precision@10 by `3.3` percentage points.
  - *Snapshot Forecast Distinction:* The `2025Q4 → 2026Q1` predictions represent forecasts generated from the `2025Q4` historical data snapshot (`actual_down` unobserved) and are excluded from all accuracy calculations.

---

## 6. Reproducibility

Run the following commands from the NextBlock project directory containing the main `README.md`.

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Reproduce Evaluation Results

The evaluation scripts use the prediction rankings stored in `results/predictions_v1.csv`.

```bash
python src/evaluation/evaluate.py
python src/evaluation/plot_results.py
```

The resulting evaluation metrics, summary tables, and figures are stored in the `results/` directory.

To regenerate the prediction rankings before evaluation, follow the [Modeling Documentation](../models/README.md).

For additional information, see:

- [Evaluation Plan](EVALUATION_PLAN.md)
- [Data Engineering](DATA_ENGINEERING_README.md)
- [Main README](../README.md)

---

Developed by Team NextBlock as part of the Business Intelligence course at Chung-Ang University, Fall 2026.