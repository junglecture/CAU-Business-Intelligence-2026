# 평가 입력 형식 (v0.2, 2026-12-04)

평가 코드(`python -m evaluation.offline`)는 아래 CSV를 받습니다. UTF-8(엑셀 저장 시 BOM 포함도 가능), 첫 줄은 열 이름입니다.
v0.1과 달라진 점: 메뉴 6개, 모델 이름 4종, 사전값 태그, 국적 구성 가중치(선택).

## 1. 모델 출력 (담당: 준화) — `model/outputs/recommendations.csv` 그대로

| 열 | 뜻 | 규칙 |
|---|---|---|
| model | 모델 이름 | `Popularity` / `Country-Evidence` / `Cultural-Neighbor` / `Social-Signal` (B0/B1/B2/B2S도 가능) |
| iso3 | 국가 코드 | 영문 3글자 (JPN, USA …) |
| rank | 추천 순위 | 나라마다 1~6이 한 번씩 |
| menu | 메뉴 코드 | `hair` `makeup` `nail` `esth` `spa` `pc`, 나라마다 한 번씩 (옛 코드 자동 변환) |
| score | 모델 점수 (로그 값, 클수록 위) | rank 순서대로 내림차순 |
| exp_share | 예상 비중 | 나라 안 합이 1 (±0.01) |
| evidence | 근거 종류 | `observed` / `social` / `borrowed` / `popularity` |
| name_ko | 국가 이름 | 선택 (없으면 `config/regions.csv`에서 채움) |
| prior | 사전값 태그 | 선택. 없으면 실행할 때 `--pred 태그=경로`로 붙임 |

`sub_menu`, `sub_menu_ko`, `sub_basis` 등 다른 열은 있어도 무시합니다.

검사 항목: 위 규칙 + Popularity는 모든 나라에서 순서가 같아야 함(다르면 경고) + 모델마다 나라 목록이 같아야 함(다르면 경고) + 3위·4위 score 동점(상위 3개가 입력 순서로 정해짐) 경고.

사전값을 두 가지로 돌렸으면 파일 두 개를 태그를 붙여 같이 넣습니다.
```bash
python -m evaluation.offline \
    --pred public_fallback=data/private/recs_public.csv \
    --pred service_korea=data/private/recs_korea.csv \
    --truth data/private/truth_service.csv --out outputs/offline_v2
```

## 2. 정답: 서비스 국적별 메뉴 비중 (담당: 인묵)

| 열 | 뜻 | 규칙 |
|---|---|---|
| iso3 | 손님 국적 | 영문 3글자. KOR은 자동 제외 |
| menu | 메뉴 코드 | `config/menus.csv`의 코드나 aliases (예: hair, HEADSPA, PHOTO) |
| share_pct | 그 국적 클릭(예약) 중 이 메뉴 비중(%) | 0 이상. 국적 안 합이 100 (사진 등 다른 메뉴 포함해도 됨) |
| period | 집계 기간 | 선택. 예: 2025-11~2026-10 |
| source | `service` | 선택. 테스트용 가짜는 `DUMMY` |

```
iso3,menu,share_pct,period,source
JPN,hair,40.0,2025-11~2026-10,DUMMY
JPN,HEADSPA,20.0,2025-11~2026-10,DUMMY
```

- **건수·방문자 수는 넣지 않습니다** (확정 사항 7). `count` 열 파일이 오면 비율로만 바꿔 쓰고 경고합니다.
- 평가 대상 6개 메뉴 밖의 메뉴는 코드가 알아서 빼고 다시 100%로 맞춥니다.
- 값이 없던 메뉴는 줄을 빼도 됩니다(0%로 처리).
- 파일 위치: `data/private/truth_service.csv` (저장소에 올라가지 않음)

## 3. (선택) 국적 구성 비중 (담당: 인묵)

가중 평균(보조 지표)용. '그룹별 국적 구성'으로 받는 비율 그대로입니다. 건수가 아닙니다.

| 열 | 뜻 |
|---|---|
| iso3 | 국적 |
| weight_pct | 해외 방문(클릭) 중 이 국적 비중(%) |

파일 위치: `data/private/country_mix.csv`. 실행할 때 `--weights data/private/country_mix.csv`.

## 4. 국가·권역 표 (`config/regions.csv`)

iso3, name_ko, region_ko, region_code. 27개국 (모델 대상 26개국 + 네덜란드 추가). 여기에 없는 나라는 '미분류'로 나옵니다.

## 5. 설정 표

| 파일 | 내용 |
|---|---|
| `config/menus.csv` | 메뉴 코드, 평가 대상 여부, 옛 코드(aliases) |
| `config/models.csv` | 모델 이름 ↔ 코드(B0…), 기준선 지정 |
| `config/priors.csv` | 사전값 태그, 공개/서비스 구분 (서비스면 리포트에 경고) |
