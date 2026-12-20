# K-뷰티 국적별 메뉴 추천 (BI 기말 프로젝트)

처음 방문한 외국인 손님에게 국적별 비의료 뷰티 메뉴 6개(헤어·메이크업·네일·에스테틱·스파·퍼스널컬러)의 추천 순서를 내고, 오프라인 평가와 A/B 테스트로 효과를 검증합니다.

## 폴더

| 폴더 | 내용 | 담당 |
|---|---|---|
| `model/` | 추천 모델 4종 (`kbrec`), 모델 설명은 `model/README.md` | 준화 |
| `evaluation/` | 오프라인 평가 코드 v2 (NDCG@3 등). 모델 폴더도 이 지표를 같이 씀 | 지후 |
| `config/` | 평가 대상 메뉴, 모델 이름표, 사전값 표, 국가·권역 표 | 공통 |
| `docs/` | 평가 설계서, 입력 형식 | 지후 |
| `data/sample/` | 코드 확인용 가짜 데이터 (숫자 의미 없음) | |
| `data/private/` | 서비스 정답·유튜브 원본 등 팀 내부 자료. **저장소에 올리지 않음** | |
| `outputs/` | 평가 결과 (저장소에 올리지 않음) | |

## 오프라인 평가 실행 (평가 코드 v2)

```bash
pip install -r requirements.txt

# 가짜 데이터로 확인
python scripts/make_sample_data.py
python -m evaluation.offline --pred data/sample/model_output_sample.csv \
    --truth data/sample/truth_DUMMY.csv --weights data/sample/country_mix_DUMMY.csv \
    --out outputs/offline_sample

# 실제 데이터: 준화 모델 출력(사전값 2가지) + 인묵 서비스 정답
python -m evaluation.offline \
    --pred public_fallback=data/private/recs_public.csv \
    --pred service_korea=data/private/recs_korea.csv \
    --truth data/private/truth_service.csv \
    --weights data/private/country_mix.csv \
    --compare "Cultural-Neighbor@service_korea - Popularity@public_fallback" \
    --out outputs/offline_v2

# 모델 폴더에서 추천 생성과 평가를 한 번에 (결과: model/outputs/offline_eval/)
cd model && python scripts/run_offline.py --truth data/service/<정답 파일>.csv

# 테스트 (평가 코드)
python -m pytest -q
```

결과 폴더에 `report.md`(요약), `per_country.csv`, `summary.csv`, `paired.csv`가 생깁니다.
지표 정의와 판정 기준은 `docs/EVAL_SPEC.md`(v0.2), 입력 형식은 `docs/DATA_CONTRACT.md`(v0.2)를 보세요.

## 규칙

- 서비스 데이터(예약 비중·전환율)는 **평가에만** 씁니다. 모델 학습이나 가중치 조정에 쓰지 않습니다.
- 유튜브 댓글 원본과 세계가치관조사 원자료는 재배포 금지라 저장소에 올리지 않습니다. 저장소는 **비공개(private)** 로 만듭니다.
- 모든 PR은 작성자가 아닌 팀원 1명이 리뷰한 뒤 병합합니다.
