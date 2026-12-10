#!/usr/bin/env python3
"""Validate the two GitHub-shareable input CSVs without model outputs.
Usage: python src/check_public_data.py
"""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(rel):
    with (ROOT/rel).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
h=read("data/public/historical_cafe_dataset_v1_1.csv")
f=read("data/public/prediction_candidate_flags_v1.csv")
assert len(h)==21516, len(h)
keys={(r["area"],r["quarter"],r["industry"]) for r in h}
assert len(keys)==len(h)
assert all(r["industry"]=="CS100010" and float(r["stores"])>0 and abs(float(r["sales"])/float(r["stores"])-float(r["per_store_sales"]))<0.01 for r in h)
assert len({(r["area"],r["prediction_quarter"]) for r in f})==len(f)
assert all((r["area"],r["prediction_quarter"],"CS100010") in keys for r in f)
assert sum(r["prediction_quarter"]=="2025Q4" and r["eligible_at_prediction_min5"]=="1" for r in f)==776
print("PASS: historical rows, keys, per-store KPI, flags, and 776 eligible 2025Q4 candidates")
print("NOT COVERED: model scores, future labels, source geographic consistency, source-data licenses")
