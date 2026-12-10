"""Project paths, deterministic identities and artifact serialization."""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def checksum(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def settings() -> dict:
    return yaml.safe_load((ROOT / 'config/settings.yaml').read_text(encoding='utf-8'))


def origins(dataset='uci') -> list[dict]:
    return yaml.safe_load((ROOT / 'config/origins.yaml').read_text(encoding='utf-8'))[dataset]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    def scalar(x):
        if isinstance(x, np.generic):
            return x.item()
        return str(x)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=scalar), encoding='utf-8',newline='\n')


def ratio(a, b):
    return a / b if b else float('nan')


def save_table(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    df = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    temporary = path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    try:
        df.to_parquet(temporary, index=False)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return df
