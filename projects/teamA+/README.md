# teamA+ — Nationality-based K-Beauty Menu Recommendation for First-time Foreign Customers

Business Intelligence — Fall 2026 · Chung-Ang University (Prof. Jason J. Jung)

**Live demo (operator dashboard):** https://bi-dashboard-sandy.vercel.app/

---

## 1. Project overview

Foreign customers who book a beauty service in Korea for the first time have no usage history, so a booking service cannot personalise the first screen (cold start). Public data on which **non-medical** beauty menus (hair, head spa, makeup, personal color, nail, skin care) each nationality prefers is also very limited.

We build a nationality-based Top-3 menu recommendation from **public statistics, cultural indices (Hofstede, World Values Survey) and YouTube comments**, and test it on a real foreign-customer booking service with an **A/B test**.

Nationality is used only as a cold-start starting point. A customer's own choices and requests always take priority; we do not treat nationality as a determinant of individual taste.

### BI decision

| Item | Content |
|---|---|
| Stakeholder | Operator of a beauty booking service for foreign visitors |
| Decision | Which menus to show and promote first to a first-time customer, by nationality |
| Data that changes the decision | Nationality-level menu preference estimates + A/B booking-form reach rate |

- **Scenario A** — the recommended screen beats the existing screen for country X → fix X's Top-3 on the first screen and promote those menus.
- **Scenario B** — no difference or worse → keep the popularity order for X and check whether X lacks evidence.
- **Scenario C** — little public data for the country → label the recommendation as "estimated" and rely on the customer's own choices.

## 2. Team

| Member | Role | Main deliverables |
|---|---|---|
| Jihu Shin (Team Lead) | Evaluation design and execution, project management, integration | Evaluation code and model comparison, final report, slides, Notion, course repository submission |
| Inmuk Choi | Data collection, labeling, service A/B operation | Public data and data specification, YouTube collection, labeling guide, A/B results, operator dashboard, demo |
| Junhwa Choi | Modeling | Menu mapping, recommendation models, comment classifier, Jupyter notebook, failure analysis |

Collaboration: Notion (tasks, meeting notes, decision log; observer: jung.lecture@gmail.com) and GitHub (code, PR review by a teammate before merge).

## 3. What is in this folder

```
teamA+/
├── README.md          ← this file (project summary)
├── code/
│   └── Business-Intelligence-Final-Project-main/   ← source code and Jupyter notebook (has its own README)
├── report/            ← final report (.docx)
├── slides/            ← final presentation (.pdf)
├── proposal/          ← project proposal (.docx)
└── dashboard/         ← link file that opens the live operator dashboard
```

| Deliverable | Path |
|---|---|
| Main notebook (whole pipeline, outputs saved) | `code/Business-Intelligence-Final-Project-main/model/notebooks/kbeauty_recommendation.ipynb` |
| Model package | `code/Business-Intelligence-Final-Project-main/model/kbrec/` |
| Shared evaluation code (NDCG@k, Hit@k, bootstrap) | `code/Business-Intelligence-Final-Project-main/evaluation/` |
| Evaluation spec / data contract | `code/Business-Intelligence-Final-Project-main/docs/EVAL_SPEC.md`, `code/Business-Intelligence-Final-Project-main/docs/DATA_CONTRACT.md` |
| Failure analysis / serving format | `code/Business-Intelligence-Final-Project-main/model/docs/FAILURE_ANALYSIS.md`, `code/Business-Intelligence-Final-Project-main/model/docs/SERVING.md` |
| Recommendation table served to the website | `code/Business-Intelligence-Final-Project-main/model/serving/recommendations.json` |
| Final report | `report/BI_Final_Report_Team_A_EN_v2.docx` |
| Slides | `slides/` |
| Project proposal (presented 2026-11-17) | `proposal/BI_Proposal_Team_A_EN.docx` |
| Live dashboard | `dashboard/bi_dashboard.html` (redirects to the URL above) |

**Detailed code documentation is in `code/Business-Intelligence-Final-Project-main/README.md` and `code/Business-Intelligence-Final-Project-main/model/README.md`.**

## 4. Method

**Menus (6):** `hair`, `makeup`, `nail`, `esth` (skin care), `spa` (head spa), `pc` (personal color) · **Countries:** 26

| Model | Idea |
|---|---|
| Popularity (B0) | Same overall popularity order for every country |
| Country-Evidence (B1) | B0 adjusted by the country's own public evidence |
| Cultural-Neighbor (B2) | Countries with no evidence borrow it from culturally similar countries (Hofstede 6D, WVS, beauty/medical behaviour) |
| Social-Signal (B2S, optional extension) | B2 plus menu interest from YouTube comments, by language group |

- Evidence is tagged by strength: **A** = government statistics / raw data, **B** = card or platform transactions, **C/D** = surveys / press. Each grade carries its own uncertainty in the model.
- Values from different sources are normalised as **lift over the overall average**.
- Medical data (dermatology, plastic surgery) is much richer than non-medical data; for non-medical menus, YouTube comments and search trends show **interest, not usage**. China could not be covered by either.

## 5. Evaluation

Primary online metric (fixed before building): **recommended-menu click → booking-form reach rate**.
Secondary: click-through rate on impressions, booking request rate, booking completion rate.

### Offline evaluation (17 countries, ground truth = each country's menu click shares on the service)

| Model (prior = Korean users' clicks) | NDCG@3 | Capture@3 | Hit@3 |
|---|---|---|---|
| Popularity (B0) | 0.894 | 0.822 | 1.000 |
| Country-Evidence (B1) | 0.907 | 0.842 | 1.000 |
| **Cultural-Neighbor (B2)** | **0.920** | **0.870** | 1.000 |
| Social-Signal (B2S) | 0.881 | 0.812 | 0.941 |
| Random order (expected) | 0.413 | 0.500 | 0.500 |

- All models score about twice the random order. Cultural-Neighbor has the highest average.
- The gains from nationality information are **not confirmed** offline (bootstrap 10,000 draws, 95% intervals include 0; e.g. B2 − B0 = +0.027 [−0.012, +0.080]).
- The clearest nationality effect is Japan (head spa and makeup clicked more; B2 rises from 0.623 to 0.987).
- Failure cases: Türkiye (nail is #1 but ranked below hair), India and Thailand (personal color ranked 6th).

### Online A/B test

Dec 6–9, 2026; visitors split 50:50 between a random menu order and the recommended order. Relative to the random order, the recommended order raised the menu click rate by **+18%** (11% → 13%) and the reservation entry rate by **+56%** (3% → 5%). Details, the conversion funnel and segment results are in the **final report** and the **live dashboard**.

## 6. Limitations

- Offline ground truth is **click share, not bookings**, and it shares the exposure bias of past screen order and of the Korean-click prior, so offline scores may be optimistic.
- The service provides **aggregated ratios only**, so sample sizes are unknown and statistical significance can be stated only to a limited degree. Precision differs a lot by country.
- One service and a short test period: results may not generalise to other businesses or seasons.
- Country-level cultural indices are not interpreted as individual taste (ecological fallacy).
- Public data covers different populations (all tourists, patients) from the service's customers.

## 7. Code and reproducibility

```bash
cd code/Business-Intelligence-Final-Project-main/model
pip install -r requirements.txt
pip install matplotlib jupyter
jupyter notebook notebooks/kbeauty_recommendation.ipynb
```

- Tested with Python 3.13. Dependencies: `code/Business-Intelligence-Final-Project-main/requirements.txt`, `code/Business-Intelligence-Final-Project-main/model/requirements.txt`.
- The notebook is saved with its outputs, so results can be read without running it.
- **Data not included in this public repository:** the service click data and some raw collected data are restricted and excluded (`code/Business-Intelligence-Final-Project-main/model/data/`, `popularity_service_korea.csv`). Without them the notebook still runs end to end; evaluation cells print a "not found" message and are skipped. See `code/Business-Intelligence-Final-Project-main/model/README.md` for which command to use with partial data.
- No API keys are stored in the code. The YouTube collector reads `YOUTUBE_API_KEY` from the environment.
