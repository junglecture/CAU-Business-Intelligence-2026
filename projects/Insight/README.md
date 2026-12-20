# Insight

Business Intelligence — Fall 2026 · Chung-Ang University

**Buzz vs Intent.** Separating hype from real visit intention in YouTube comments about Seoul, by language market.

## Demo

- **Demo video (3 min):** https://youtu.be/_89QMdG47iI
- **Live dashboard:** https://insight-cau.streamlit.app/
- **Static explorer:** [`web/index.html`](web/index.html), a single file that opens in any browser with no installation

## Project overview

### The question

Travel guides usually pick places by how often they are talked about. A place being talked about is not the same as people going there. We test whether mention count actually tracks where people want to go, and build a per-language alternative based on visit intention.

### Data

45,539 YouTube comments on Seoul travel videos, about 34 places, in five languages (English, Korean, Chinese, Japanese, Vietnamese), published from November 2024 to October 2026. The data is split at 1 January 2026: intention is measured in period 1, and post-visit comments ("I went there") are counted in period 2. A place is ranked in a language only if it has at least 20 period-1 comments in that language, which gives 97 place-language cells.

### Method

1. Every comment is labelled by an LLM with four binary labels: hype, visit intention, friction (a practical problem such as cash only, queues or overcharging) and post-visit.
2. The labels are checked against 400 hand-labelled comments, following the rules in [`labelling/LABELLING_PROTOCOL.md`](labelling/LABELLING_PROTOCOL.md).
3. For each language, places are ranked two ways: by intention share (period 1) and by mention count (period 1, the current practice).
4. Both rankings are tested against period-2 post-visit comments.

### Results

| Question | Metric | Result |
|---|---|---|
| Does the classifier match people? | macro-F1 against the hand-labelled set | 0.684 over 400 comments; 0.734 on English |
| Is intention better than counting? | Spearman and Precision@10 against period-2 post-visit comments | intention 0.40 / 0.40; mention count 0.63 / 0.80 |
| Is it intention, or just volume? | Poisson regression with mention volume controlled | intention +3.53, p = 0.014 with robust standard errors, p = 0.050 clustered by place, so borderline |
| Do the guides need to differ? | Jaccard overlap between language top-10 lists | mean 0.30, range 0.11 to 0.54 |

**Main finding.** Mention count predicts later visits better than intention does, so intention is not a replacement for counting. It is a second signal: it points to places that counting misses, and the per-language top-10 lists overlap so little that one guide translated into five languages is not enough. The dashboard therefore shows both rankings side by side.

**Who would use it.** A guide planner at a tourism organisation choosing places and warnings for each language edition. See [`SERVICE_SCENARIO.md`](SERVICE_SCENARIO.md).

### Known limits

- **Language is not nationality.** Comments are grouped by the language they are written in. English in particular is a mixed group.
- **Viral videos.** Comment counts are not capped per video, so a place whose comments come mostly from one upload can show an extreme share. The dashboard warns when a single video supplies 40% or more of a cell.
- **Vietnamese** has only 5 period-2 post-visit comments, too few to validate its ranking. The dashboard says so instead of showing a number.

### Team

| Member | Contribution |
|---|---|
| 짠티마이타잉 | Method: LLM labelling pipeline, panel construction, evaluation, stricter friction rule ([`method/`](method/)) |
| 딩정 | Data: YouTube collection, language detection, place matching, dataset export ([`data_pipeline/`](data_pipeline/)) |
| 크레센시아 베니다 | Validation and presentation: labelling protocol, scoring, dashboard, static explorer, service scenario, demo video ([`labelling/`](labelling/), [`dashboard/`](dashboard/), [`web/`](web/)) |

## Code and reproducibility

| Folder | What it does | Details |
|---|---|---|
| [`data_pipeline/`](data_pipeline/) | Collects comments with the YouTube Data API and exports the dataset | [`data_pipeline/README.md`](data_pipeline/README.md) |
| [`method/`](method/) | Labels comments with an LLM, builds the place-by-language panel, runs the evaluation | [`method/README.md`](method/README.md) |
| [`labelling/`](labelling/) | Hand-labelling protocol and the script that scores labels | |
| [`bi_out/`](bi_out/) | `panel.csv`, the aggregated result the dashboard reads | |
| [`dashboard/`](dashboard/) | Streamlit dashboard | |
| [`web/`](web/) | Static version of the results, no server needed | |

The pipeline runs in this order: `data_pipeline` → `method` → `bi_out/panel.csv` → `dashboard`.

**Run the dashboard locally** (Python 3.10 or newer):

```bash
cd projects/Insight/dashboard
pip install -r requirements.txt
streamlit run app.py
```

It opens at `http://localhost:8501` and reads `../bi_out/panel.csv`. No API key is needed.

**Rebuild everything from scratch** needs a YouTube Data API key (collection) and an Anthropic API key (labelling). Keys are read from the environment or a local `.env` file and are never committed. See the two folder READMEs for the exact commands.

## Deliverables

- Proposal
- Source code / notebooks: this folder
- Presentation
- Final report
- Demo video: https://youtu.be/_89QMdG47iI
- Working prototype: https://insight-cau.streamlit.app/

## Data and licensing

Only include data and materials that may be shared in this repository. Do not commit credentials or sensitive personal information.

- **In this repository:** `bi_out/panel.csv`, which holds only counts and shares per place and language.
- **Short quotations:** `dashboard/friction_examples.csv`, `dashboard/friction_translations.csv` and `web/index.html` quote a few public comments as examples, without author, comment ID or video ID.
- **No credentials** are stored. API keys are typed at run time or kept in a local `.env` file.
