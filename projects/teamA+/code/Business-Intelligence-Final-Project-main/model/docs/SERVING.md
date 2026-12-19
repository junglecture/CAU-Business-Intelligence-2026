# 매일 갱신과 서비스 연동

유튜브 댓글을 매일 수집해 추천을 다시 계산하고, 서비스가 읽어 갈 JSON 파일 하나를 올립니다.

```
매일 03:00 (한국 시간), GitHub Actions
 1. 영상 1,014개의 최신 댓글을 가져옴 (지난 실행 이후에 달린 것만 셈)
 2. 키워드 규칙으로 메뉴 라벨을 붙임
 3. 언어권 × 메뉴 × 영상별 건수를 집계표에 날짜별로 추가     ← 댓글 원문은 저장하지 않음
 4. 추천 모델을 다시 계산
 5. 출력 점검을 통과하면 serving/recommendations.json 갱신
 6. `serving` 브랜치에 올림
                 │
                 ▼
서비스 서버가 읽기 전용 토큰으로 파일을 가져감
```

## 1. 켜는 방법 (한 번만)

1. 이 브랜치를 `main`에 병합합니다. 예약 실행은 기본 브랜치에 있는 워크플로만 돕니다.
2. 저장소 Settings → Secrets and variables → Actions에 비밀값을 넣습니다.

| 이름 | 필수 | 내용 |
|---|---|---|
| `YOUTUBE_API_KEY` | 필수 | YouTube Data API v3 키 (Google Cloud 콘솔에서 발급) |
| `SERVICE_PRIOR_CSV` | 선택 | `model/config/popularity_service_korea.csv` 파일 내용 전체. 없으면 공개 자료 기반 기본값을 쓰고 JSON에 `"prior": "public_fallback"`으로 표시됩니다 |

3. Actions 탭 → "Daily YouTube refresh" → Run workflow로 한 번 직접 실행해 확인합니다.

API 사용량은 하루 약 1,000~3,000 단위입니다 (기본 한도 10,000). 영상 하나당 댓글 한 페이지(100개)가 1단위이고,
새 댓글이 많은 영상만 최대 3페이지까지 읽습니다. 새 영상을 찾는 검색(1회 100단위)은 하지 않습니다.

직접 돌려볼 때:
```bash
cd model
pip install -r requirements.txt -r requirements-collect.txt
YOUTUBE_API_KEY=... python scripts/collect_youtube.py --max-videos 20   # 시험 실행, 아무것도 쓰지 않음
YOUTUBE_API_KEY=... python scripts/collect_youtube.py                   # 집계표에 오늘 날짜로 추가
python scripts/export_serving.py                                        # JSON 갱신
```

## 2. 서비스에서 읽는 방법

```
GET https://api.github.com/repos/G0od-JH/Business-Intelligence-Final-Project/contents/model/serving/recommendations.json?ref=serving
Authorization: Bearer <토큰>
Accept: application/vnd.github.raw
```

- 토큰은 fine-grained token으로, 이 저장소 하나에 **Contents 읽기 전용** 권한만 줍니다.
- 토큰은 서버에만 둡니다. 브라우저로 내려가는 코드에 넣으면 노출됩니다.
- 요청마다 깃헙을 부르지 말고, 서버에서 몇 시간에 한 번 가져와 저장해 둡니다.
- 가져오기에 실패하면 마지막으로 받은 파일을 그대로 씁니다. 그것도 없으면 `default` 순서를 씁니다.
- 자동 실행이 한 번도 돌기 전에는 `serving` 브랜치가 없습니다. 그때는 `ref=main`으로 읽으면 처음 올린 파일이 나옵니다.

## 3. JSON 내용

```json
{
  "updated_at": "2026-12-11T06:48:13Z",
  "code_version": "676b1c1",
  "top_k": 3,
  "recommended_model": "Cultural-Neighbor",
  "models": ["Cultural-Neighbor", "Social-Signal"],
  "prior": "service",
  "menus": {"hair": "Hair", "makeup": "Makeup", "nail": "Nail", "esth": "Skin care", "spa": "Spa", "pc": "Personal color"},
  "default": ["hair", "nail", "esth"],
  "youtube": {"collected_through": "...", "daily_runs": 0, "periods_after_baseline": 0,
              "menu_mentions_baseline": 9547, "menu_mentions_added": 0},
  "by_country": {
    "JPN": {
      "name": "Japan",
      "language_group": "일본어",
      "Cultural-Neighbor": {"top": ["hair", "makeup", "spa"], "evidence": ["borrowed", "observed", "observed"], "order": ["hair", "makeup", "spa", "pc", "nail", "esth"]},
      "Social-Signal":     {"top": ["hair", "makeup", "pc"],  "evidence": ["social", "observed", "observed"],   "order": ["hair", "makeup", "pc", "spa", "nail", "esth"]},
      "youtube_lift": {"hair": 0.59, "makeup": 0.85, "nail": 1.27, "spa": 0.65, "pc": 2.78}
    }
  }
}
```

| 항목 | 뜻 |
|---|---|
| `by_country.<국가코드>.<모델>.top` | 첫 화면에 보여줄 메뉴 3개 (순서대로) |
| `…​.evidence` | 각 자리의 근거: `observed` 그 나라 공개 수치 / `social` 유튜브만 / `borrowed` 비슷한 나라 / `popularity` 근거 없음 |
| `…​.order` | 메뉴 6개 전체 순서 |
| `youtube_lift` | 그 나라 언어권이 평균 언어권보다 그 메뉴를 얼마나 더 언급하는지 (1.0 = 평균). 언어가 대응되지 않는 나라에는 없음 |
| `default` | 목록에 없는 나라에 쓸 순서 (인기순) |
| `youtube` | 수집 현황: 마지막 수집 시각, 실행 횟수, 처음 수집분과 이후 추가분의 메뉴 언급 수 |

클릭 데이터, 점수, 예상 비중, 댓글은 이 파일에 들어가지 않습니다.

## 4. 어느 모델을 쓸까

| 모델 | 매일 바뀌나 | 오프라인 평가 |
|---|---|---|
| `Cultural-Neighbor` | 아니요 (공개 통계만 씀) | 가장 좋음 |
| `Social-Signal` | 예 (유튜브 댓글이 쌓이면 바뀜) | Cultural-Neighbor보다 낮음 |

순위는 `Cultural-Neighbor`로 보여주고, `youtube_lift`가 높은 메뉴에 "요즘 관심 상승" 같은 표시를 붙이는 방식을 권합니다.
`Social-Signal`을 그대로 쓰면 유튜브에 따라 순위가 매일 달라지지만, 지금까지의 평가로는 더 정확하다는 근거가 없습니다.

## 5. 알아둘 것

- 유튜브 API는 댓글을 최신순으로 줄 때 답글이 아닌 최상위 댓글만 줍니다. 답글은 세지 않습니다.
- 한 번에 영상당 최신 300개까지만 봅니다. 하루 사이에 그보다 많이 달린 영상은 일부를 놓칩니다.
- 수집 대상은 처음에 찾은 영상 1,014개로 고정입니다. 새 영상은 `config/social/youtube_videos.csv`에 직접 추가합니다.
- 같은 날 두 번 실행하면 그날 기록을 덮어쓰므로, 두 번째 실행이 센 댓글만 남습니다. 하루 한 번만 실행하세요.
- 에스테틱은 검색어가 없어서 유튜브 근거가 없습니다.
