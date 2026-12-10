#!/usr/bin/env python3
"""Open every dashboard page without a browser and check the demo figures.
Usage (from the repository root): python tests/check_dashboard.py
"""
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"
sys.path.insert(0, str(DASHBOARD))
logging.disable(logging.WARNING)

from streamlit.testing.v1 import AppTest  # noqa: E402

CHUNG_ANG, NORYANGJIN = "3110840", "3110828"
# Page, session state to start from, text that must appear on the page.
CHECKS = [
    ("historical_trends", {"district_code": CHUNG_ANG}, ["Chung-Ang University", "₩41,741,724"]),
    ("area_map", {}, ["₩41.7M", "Tree-based model", "#284 / 776"]),
    ("risk_ranking", {"district_code": CHUNG_ANG}, ["Tree-based model (ML)", "#284 of 776"]),
    ("risk_ranking", {"district_code": NORYANGJIN}, ["#575 of 776"]),
    ("district_comparison", {"compare_codes": [CHUNG_ANG, NORYANGJIN]}, ["#284 of 776", "#575 of 776"]),
    ("model_evaluation", {}, ["Precision@20", "Tree-based model (ML) 61.7%"]),
]


def page_text(app: AppTest) -> str:
    parts = [str(e.value) for kind in ("title", "header", "subheader", "markdown", "caption", "metric")
             for e in getattr(app, kind)]
    parts += [frame.value.to_string() for frame in app.dataframe]
    return "\n".join(parts)


failures = 0
for page, state, expected in CHECKS:
    app = AppTest.from_file(str(DASHBOARD / "pages" / f"{page}.py"), default_timeout=90)
    for key, value in state.items():
        app.session_state[key] = value
    app.run()
    problems = [e.message for e in app.exception] + [e.value for e in app.error]
    text = page_text(app)
    problems += [f"missing text: {item}" for item in expected if item not in text]
    failures += bool(problems)
    print("FAIL" if problems else "ok  ", page, "; ".join(problems))

if failures:
    sys.exit(f"FAIL: {failures} of {len(CHECKS)} page checks")
print("PASS: every page opens and shows the demo figures")
print("NOT COVERED: the browser itself, map background tiles, menu clicks")
