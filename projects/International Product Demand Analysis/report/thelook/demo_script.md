# Merchandising demonstration and recording workflow

Use the verified `thelook` artifacts and historical origin **THELOOK-3**. This demonstrates historical decisions, not current inventory recommendations. The markets illustrate actual validation choices or differing historical support; they do not change the evaluation cohort.

## Preparation

From the project directory run `python -m streamlit run dashboard/app.py --server.headless true`. Open http://localhost:8501, use a 1440 × 900 or larger browser window, and keep K=10. Close notifications and avoid showing customer identifiers, credentials or terminal environment variables. The dashboard contains anonymized product-discovery examples only.

## Narrated sequence, approximately six minutes

| Time | Screen and action | Narration |
| --- | --- | --- |
| 0:00–0:35 | Executive overview; select `thelook` | “We have ten featured slots for each storefront. The question is when local evidence justifies a different assortment.” Show actual purchase coverage and the historical dates. |
| 0:35–1:20 | Market intelligence; select **China** | Read its order count, customer coverage and concentration. Compare local/global penetration and a high-lift product with at least five supporting orders. |
| 1:20–2:20 | Assortment planner; origin **THELOOK-3**, **China**, global then policy | Compare actual ranked lists. Read the selected strategy and validation explanation. Explain that the decision existed before the displayed test period. |
| 2:20–3:00 | Collective purchasing intelligence | Show community support and stability, geographic composition and coverage. State explicitly if a community method fell back to hybrid. |
| 3:00–3:45 | Product relationships; choose an assortment product | Read support, confidence and lift; use the bounded network. Explain that an observed complement is not evidence of extra sales from showing a bundle. |
| 3:45–4:40 | Strategy evaluation; same origin and market | Label results retrospective. Compare identical-cohort hit rates, uncertainty and K sensitivity. Keep personalized and basket tasks separate. |
| 4:40–5:30 | Assortment planner; change to **Colombia** | Read its actual validation decision and support. If evidence is insufficient, explain global fallback as an evidence limitation, not a demonstrated failure of localization. |
| 5:30–6:00 | Export assortment CSV; data quality | Export the displayed table. Show source/license and limitations. Conclude with the supported decision rather than a causal revenue claim. |

## Screenshots to retain

Save PNG screenshots in `report/screenshots/`: `01_overview.png`, `02_market_China.png`, `03_planner_China.png`, `04_collective.png`, `05_relationships.png`, `06_evaluation.png`, and `07_planner_Colombia.png`. Each screenshot should show dataset, origin and relevant support/fallback labels. When automated captures are supplied, inspect them before recording; data tables remain the numerical source of truth.

## Exact recording instructions

Windows: open the browser on the app, press **Win+G**, use the Capture widget, and start recording with **Win+Alt+R**. Follow the sequence above, using a microphone if narration is needed. Stop with **Win+Alt+R**, review the saved file in Videos/Captures, and copy the accepted recording to `report/demo_video.mp4` only if its size is suitable for the submission channel. Linux: use OBS Studio with a browser-window source and microphone source, output 1920×1080 at 30 fps, record the same sequence, and review the full result. Large video files should be submitted through the course's supported channel rather than Git.

An 80-second annotated walkthrough is available as `report/demo_walkthrough.mp4`. It uses verified actual application captures and has no spoken narration. It is a screenshot walkthrough rather than continuous screen recording. The six-minute narrated recording instructions remain available for the course presentation.
