# Data

The raw and cleaned comment files are **not** committed to this public repository.
They contain text written by YouTube users and were collected through the YouTube Data API,
whose terms do not allow us to republish that content. Anyone can rebuild the dataset with
`Team_Global_YouTube_Collection_2.ipynb` and their own API key.

## Dataset summary (collected 7 Dec 2026)

| Item | Count |
|---|---|
| Videos (26 searches, published since Jan 2024) | 242 |
| Raw top-level comments | 9,982 |
| Clean comments (English + Japanese) | 8,224 |

| Language | Cafes | Clothing | Skincare | General | Total |
|---|---|---|---|---|---|
| English | 1,663 | 865 | 842 | 2,504 | 5,874 |
| Japanese | 802 | 488 | 828 | 232 | 2,350 |

Removed during cleaning: 1,239 Korean, 416 emoji-only or too short, 72 duplicate and 31 Chinese comments.

## Files produced by the notebook (kept locally / in the team workspace)

| File | Contents |
|---|---|
| `youtube_comments_clean.csv` | One row per comment: platform, comment ID, video ID, search query, category, video title, language, cleaned text, likes, replies, posted time, retrieval time |
| `youtube_videos.csv` | One row per video: ID, query, category, title, channel, publish date, views, comment count, description |

No usernames or channel IDs of commenters are stored.

## Other sources

- **TourAPI 4.0 / data.go.kr** – place list for name matching (open API).
- **KTO International Visitor Survey** – public statistics used for evaluation.
- **Reddit** (r/koreatravel, r/seoul) – planned as an optional check set; Reddit stopped accepting new public API access requests on 31 Oct 2026, so no Reddit data was collected (`Team_Global_Reddit_Collection.ipynb` documents the attempt).
