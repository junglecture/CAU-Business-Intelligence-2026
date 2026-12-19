# kbrec: 국적별 K-뷰티 메뉴 추천 모델

처음 온 외국인 손님에게 국적만 보고 6개 메뉴(`hair` `makeup` `nail` `esth` `spa` `pc`)의
추천 순서를 냅니다. 아래 "빠른 시작"만 따라 하면 실행됩니다. 모델 설명과 결과, 한계는 그 아래
영문 설명에 있습니다.

## 빠른 시작

### 1. 받은 자료 넣기
데이터는 저장소에 없습니다. 팀에서 따로 받은 자료를 아래 위치에 넣어 주세요.
(`data/`와 `popularity_service_korea.csv`는 `.gitignore`에 있어서 커밋되지 않습니다.)

```
model/
├── config/
│   └── popularity_service_korea.csv      ← 서비스 한국 사용자 클릭 비율 (기본 인기 비중)
└── data/
    ├── KBeauty_PublicEvidence_v3/        ← 공개 통계 묶음 (필수)
    ├── KBeauty_labeling_final/           ← 라벨링 기준 + 유튜브 댓글 라벨 (유튜브 근거용)
    └── service/
        └── service_clicks_by_country_20261128.csv   ← 해외 클릭 = 평가 정답
```

### 2. 설치와 실행
모든 명령은 **`model/` 폴더 안에서** 실행합니다.

```bash
cd model
pip install -r requirements.txt

# 추천 결과 만들기 + 서비스 클릭으로 평가
python scripts/run_offline.py --truth data/service/service_clicks_by_country_20261128.csv
```

자료가 일부만 있을 때:

| 상황 | 명령 |
|---|---|
| 평가 정답이 없음 (추천만 만들기) | `python scripts/run_offline.py` |
| 유튜브 댓글 자료가 없음 | `python scripts/run_offline.py --no-social` |
| 한국 클릭 비율 파일이 없음 | `python scripts/run_offline.py --popularity config/popularity_public_fallback.csv` |
| 공개 통계 묶음만 있음 | `python scripts/run_offline.py --no-social --popularity config/popularity_public_fallback.csv` |

### 3. 결과 보기
결과는 `model/outputs/`에 생깁니다 (저장소에 올라가지 않음).

| 파일 | 내용 |
|---|---|
| `recommendations.csv` | **모델 출력.** 모델 × 국가 × 메뉴마다 한 줄 (순위, 점수, 예상 비중, 근거 종류, 세부 메뉴) |
| `offline_eval_summary.csv` | 모델별 NDCG@k, Hit@k (`--truth`를 줬을 때) |
| `offline_eval_by_country.csv` | 국가별 점수 |
| `social_evidence.csv` | 유튜브 댓글로 계산한 언어권별 메뉴 관심도 |
| `loo_public.csv` | 공개 근거만으로 한 내부 검증 |

화면에는 국가별 상위 3개 추천과 평가 표가 출력됩니다.

### 4. 평가 코드(`evaluation/`)와의 관계
`--truth`를 주면 `run_offline.py`가 추천을 만든 뒤 저장소 루트의 공용 평가 코드
(`evaluation/`, 평가 설계서 v0.2)를 불러 `outputs/offline_eval/report.md`를 만듭니다.
사전값 태그는 `--popularity` 파일 이름에서 정해집니다 (`popularity_service_korea.csv` → `service_korea`).
사전값 두 가지 결과를 한 표로 보려면 `outputs/recommendations.csv`를 사전값별로 복사해 두고
루트에서 `python -m evaluation.offline --pred 태그=경로 --pred 태그=경로 ...`로 실행합니다.
NDCG@k·Hit@k 함수도 `evaluation/metrics.py` 하나만 씁니다 (`kbrec/evaluate.py`는 가져다 씀).

### 5. 그 밖의 명령
```bash
python scripts/build_social_tables.py   # 처음 수집한 유튜브 댓글 → 집계표 (config/social)의 기준 기간
python scripts/collect_youtube.py       # 새 댓글을 세어 집계표에 오늘 날짜로 추가 (YOUTUBE_API_KEY 필요)
python scripts/export_serving.py        # 서비스가 읽는 serving/recommendations.json 갱신
python tests/test_kbrec.py          # 모델 테스트 (자료가 다 있어야 통과)
python tests/test_classifier.py     # 댓글 분류기 테스트
python scripts/train_classifier.py --no-embedding   # 댓글 분류기 비교 (키워드 / TF-IDF)
python scripts/train_classifier.py  # 임베딩 모델까지 비교: pip install -r requirements-embedding.txt 필요,
                                    # 처음 실행할 때 모델을 내려받고 몇 분 걸립니다
```

### 6. 노트북과 문서
| 파일 | 내용 |
|---|---|
| `notebooks/kbeauty_recommendation.ipynb` | 전체 과정을 한 번에 실행: 데이터 점검, 모델 4개 비교, 평가와 95% 구간, 실패 사례, 가정값 민감도, 댓글 분류기, 출력 점검, 운영자용 요약. 실행 결과가 저장돼 있어 열기만 해도 보입니다 |
| `docs/FAILURE_ANALYSIS.md` | 실패 사례 분석 (오프라인) |
| `docs/SERVING.md` | 매일 자동 갱신(GitHub Actions)을 켜는 방법, 서비스에서 JSON을 읽는 방법 |

유튜브 근거는 댓글 원문 대신 `config/social/`의 집계표(건수와 공개 영상 ID만, 댓글 원문·댓글 ID 없음)에서 계산합니다.
매일 수집한 새 댓글은 날짜별 기간으로 같은 집계표에 쌓입니다.
모델이 읽는 공개 통계 4개는 `data_public/`에도 들어 있어서, 전체 묶음이 없어도 실행됩니다.

### 7. 자주 바꾸는 설정 (`config/`)
| 파일 | 바꾸면 달라지는 것 |
|---|---|
| `nonmedical_evidence.csv` | 나라별 근거 (나라, 메뉴, 평균 대비 배수, 신뢰 등급) |
| `language_country_map.csv` | 유튜브 댓글 언어를 어느 나라로 볼지 |
| `social/youtube_video_menu_counts.csv` | 유튜브 집계표 (기간 × 언어권 × 메뉴 × 영상). 스크립트가 관리 |
| `social/youtube_videos.csv` | 매일 댓글을 확인할 영상 목록. 새 영상은 여기에 추가 |
| `social/label_keywords.csv` | 댓글에 메뉴 라벨을 붙이는 키워드 (라벨링 기준 v2.2) |
| `extra_countries.csv` | 추천 대상 나라 추가 (문화 점수 필요) |
| `popularity_*.csv` | 모든 나라 공통의 기본 인기 비중 |

---

## Model description (English)

Recommends the order of the 6 service menus (`hair`, `makeup`, `nail`, `esth`, `spa`, `pc`;
labelling guide v2.2 in `data/KBeauty_labeling_final/1_criteria/`) for a first-time guest,
by nationality. Sub-menus (cut, colour, head spa, ...) are for analysis, not model targets.
Old codes in input files (HEADSPA, PERSONAL_COLOR, NAIL_LASH, SKINCARE_SPA) are mapped automatically.

| Model | Idea |
|---|---|
| Popularity (baseline) | Same order for everyone (overall menu share) |
| Country-Evidence | Country's own lift evidence, shrunk toward 0 (empirical Bayes) |
| Cultural-Neighbor | Own evidence shrunk toward similar countries; no evidence → borrow from neighbours. Similarity = Hofstede 6-D + World Values Survey (emancipative, secular) + beauty participation (Inbound Tourist Survey) + dermatology/plastic-surgery lift (DataLab) |
| Social-Signal | Cultural-Neighbor plus YouTube-comment evidence: how much more a language group talks about a menu than the average language group (`kbrec/social.py`) |

## Run

```bash
pip install -r requirements.txt
python tests/test_kbrec.py          # recommender + social evidence tests
python tests/test_classifier.py     # comment classifier tests
python scripts/run_offline.py --truth data/service/service_clicks_by_country_20261128.csv
python scripts/run_offline.py --no-social                                  # public evidence only
python scripts/run_offline.py --popularity config/popularity_public_fallback.csv
python scripts/train_classifier.py  # comment labellers (add requirements-embedding.txt for the embedding rows)
```

Outputs go to `outputs/`.

`recommendations.csv`: 624 rows = 4 models x 26 countries x 6 menus.

| Column | Meaning |
|---|---|
| `model` | `Popularity` / `Country-Evidence` / `Cultural-Neighbor` / `Social-Signal` |
| `iso3`, `name_ko` | country |
| `rank` | 1-6 (top-3 = rank <= 3) |
| `menu` | `hair` `makeup` `nail` `esth` `spa` `pc` |
| `score`, `exp_share` | log score; expected share (sums to 1 per model and country) |
| `evidence` | `observed` (the country's public evidence) / `social` (only YouTube evidence) / `borrowed` (from similar countries) / `popularity` |
| `sub_menu`, `sub_menu_ko` | the specific sub-menu the country's language group mentions most inside that menu. **Descriptive only: not a model target, not evaluated** |
| `sub_basis` | the language group the sub-menu comes from, or `all languages` when the country has no mapped language or too few comments |

Other files: `social_evidence.csv` (YouTube evidence rows with counts, effective sample size,
lift and standard error), `loo_public.csv`, `offline_eval_summary.csv`,
`offline_eval_by_country.csv`, `classifier_cv.csv`, `classifier_cv_predictions.csv`,
`youtube_labels_pred.csv`.

## Inputs

- `data/KBeauty_PublicEvidence_v3/`: public evidence bundle (read only)
- `data/KBeauty_labeling_final/`: labelling guide v2.2, 600 gold comments, 50,537 keyword-labelled
  comments (read only)
- `data/service/`: service clicks by country = evaluation ground truth. **Counts are reconstructed
  from a percentage table; see its README**
- `config/popularity_service_korea.csv`: popularity prior = Korean users' menu clicks on the
  service. Default. Foreign clicks are the ground truth and are never used as input.
  **Service data: not in the repository, shared privately** (like everything under `data/`)
- `config/popularity_public_fallback.csv`: the earlier prior from public numbers plus assumptions
  (hair 56%, pc 21%, spa 14%, others 3% each); kept for comparison
- `config/nonmedical_evidence.csv`: hand-curated country x menu lift, one row per source,
  with grade (B/C/D -> standard error) and source ids from the bundle
- `config/language_country_map.csv`: which countries a comment language group stands for, and
  the minimum standard error of that evidence
- `config/extra_countries.csv`: countries added on top of the bundle's target list (currently the
  Netherlands, a country with no beauty statistics at all). Culture scores only, so it is recommended for by borrowing
- `config/truth_template.csv`: format for service ground truth (`iso3, menu, share_pct`; shares only, see `docs/DATA_CONTRACT.md` v0.2)

## Results (2026-12-02)

Offline evaluation on the service click shares of 7 countries. The sample is small, and two
countries account for 75% of it (Japan 50%, USA 25%). Service data is reported as shares only.

| Model | NDCG@3 | Hit@3 | NDCG@3 (click-weighted) | Hit@3 (click-weighted) |
|---|---|---|---|---|
| Popularity | 0.652 | 0.857 | 0.581 | 0.50 |
| Country-Evidence | 0.667 | 0.857 | 0.643 | 0.50 |
| Cultural-Neighbor | **0.734** | **1.000** | **0.798** | **1.00** |
| Social-Signal | 0.701 | 0.857 | 0.658 | 0.50 |

Hit@3 follows the shared definition in `evaluation/metrics.py`: when a country's most-clicked menus are
tied, any of them in the top three counts. (Before the evaluation code was unified, ties counted only
the first menu, which gave 0.714 for Country-Evidence and Social-Signal and 0.857 for Cultural-Neighbor.)

- Cultural-Neighbor is the best model. Resampling the clicks 4,000 times (`bootstrap_ndcg`), its
  click-weighted NDCG@3 beats Popularity by +0.22 (95% interval +0.08 to +0.32). The interval covers click
  noise only: with 7 countries and Japan holding half the clicks, this is a preliminary result.
- **Adding the YouTube evidence did not help on this data** (Social-Signal 0.658 against
  Cultural-Neighbor 0.798, click-weighted). The main cause is Japan: Japanese
  comments rarely mention spa (lift 0.65), while spa is Japan's most clicked menu.
- With the earlier public-assumption prior all models gave the same top-3 as Popularity
  (NDCG@3 0.690 each). The prior, not the models, was hiding the country differences.
- Leave-one-country-out on public evidence (MAE of log-lift): Popularity 0.685,
  Country-Evidence 0.685, Cultural-Neighbor 0.509, Social-Signal 0.549.

Comment labellers on the 600 gold comments (5-fold CV grouped by video, macro-F1 over 6 menus):

| Labeller | Macro-F1 | Micro-F1 |
|---|---|---|
| Keyword rules (no training) | **0.747** | **0.764** |
| TF-IDF + LR (comment) | 0.585 | 0.580 |
| TF-IDF + LR (comment + title) | 0.578 | 0.597 |
| Embedding + LR (comment) | 0.667 | 0.685 |
| Embedding + LR (comment + title) | 0.705 | 0.728 |

- Multilingual embeddings beat TF-IDF by 0.12, and the video title helps them (+0.04).
- No learned model beats the keyword rules yet, so the social evidence keeps using the keyword
  labels. `youtube_labels_pred.csv` (embedding model on all comments) is not used: trained on a
  sample where 3 in 4 comments are about a menu, it calls 58% of all comments menu comments
  (keyword rules: 18%).

Assumed values (`kbrec/sensitivity.py`): changing the assumed lift of 1.5, the standard error per
evidence grade or the three neighbour settings one at a time, Cultural-Neighbor stays ahead of
Popularity in all 12 settings (gap +0.06 to +0.28). The direction is robust; the size is not.

## Known limits

- **Ground truth is a small sample of service clicks**, dominated by two countries. Do not tune
  models on it; the online A/B test is the independent check.
- **Gold labels are an AI first pass** (`사람_검토` is empty, the 60-comment cross-check is not
  done). They were made with the keyword draft in view, which favours the keyword rules in the
  comparison above.
- Public non-medical evidence covers 10 countries and is all "up" signals (reports only name
  leaders). The YouTube evidence is the only source of "down" signals.
- `esth` has no evidence of any kind: no public number, and no YouTube search term was run for it.
  It keeps its popularity share, so it moves up the ranking whenever the other menus get
  "down" signals from comments (e.g. Thailand, Vietnam under Social-Signal). Treat those `esth`
  ranks as an artefact of missing data, not a finding.
- Comments are concentrated in few videos: effective sample sizes are 2-24 per language and
  menu, against 3-1,183 raw comments.
- A comment's language is not a nationality. English is copied to USA/GBR/CAN/AUS, Traditional
  Chinese to TWN/HKG, Indonesian-Malay to IDN/MYS, each with a larger standard error.
- Sub-menus come from keyword labels where "not sure which" is common (hair 63%).
