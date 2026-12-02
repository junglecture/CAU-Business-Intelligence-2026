"""Local review notes, separate from source request status and model inputs."""
from pathlib import Path
import sqlite3
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[1] / 'outputs/review_workspace.sqlite3'
STATUSES = ['미검토', '검토 중', '검토 완료']
ACTIONS = ['미정', '배정 확인', '현장 확인', '부서 협의', '추가 확인 불필요']


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute('''CREATE TABLE IF NOT EXISTS reviews (
        request_id TEXT PRIMARY KEY, review_status TEXT NOT NULL,
        next_action TEXT NOT NULL, memo TEXT NOT NULL, updated_at TEXT NOT NULL)''')
    return connection


def load_reviews(path=DB_PATH):
    if not Path(path).exists():
        return {}
    with connect(path) as connection:
        return {r['request_id']: dict(r) for r in connection.execute('SELECT * FROM reviews')}


def save_review(request_id, status, action, memo, path=DB_PATH):
    if status not in STATUSES or action not in ACTIONS:
        raise ValueError('올바른 검토 상태와 다음 조치를 선택해주세요.')
    if len(memo) > 2000:
        raise ValueError('메모는 2,000자 이내로 입력해주세요.')
    with connect(path) as connection:
        connection.execute('''INSERT INTO reviews VALUES (?,?,?,?,?)
            ON CONFLICT(request_id) DO UPDATE SET review_status=excluded.review_status,
            next_action=excluded.next_action,memo=excluded.memo,updated_at=excluded.updated_at''',
            (str(request_id), status, action, memo.strip(), datetime.now(timezone.utc).isoformat()))
