import json
import sys
from pathlib import Path

import pandas as pd

from clean import announcements_table, monthly_table
from figures import make_figures
from impact import game_impact
from labels import load_rules

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"


def latest_snapshot():
    """Finds the most recent snapshot. Stops if there is none.

    @return: newest folder in data/raw (Path)
    """
    folders = sorted(p for p in (ROOT / "data" / "raw").iterdir() if p.is_dir())
    if not folders:
        sys.exit("No snapshot in data/raw. Run src/collect.py first.")
    return folders[-1]


def process(game, rules):
    """Runs the three steps for one game: monthly table, labels, comparison with the trend.

    @param game: one game from a snapshot (dict)
    @param rules: rules from load_rules
    @return: (monthly, announcements, impact, baseline)
    """
    monthly = monthly_table(game)
    news = announcements_table(game, rules)
    impact, baseline = game_impact(monthly, news)
    return monthly, news, impact, baseline


def main():
    """Processes a snapshot for all games and writes data/processed and report/figures.
    Uses the folder given as first argument, or the latest snapshot.
    """
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else latest_snapshot()
    rules = load_rules()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    order = [g["appid"] for g in json.loads((ROOT / "config" / "games.json").read_text())]
    paths = sorted(folder.glob("*.json"), key=lambda p: order.index(int(p.stem)) if int(p.stem) in order else len(order))
    news, impacts, baselines = [], [], []
    for path in paths:
        game = json.loads(path.read_text())
        monthly, n, impact, baseline = process(game, rules)
        monthly.to_csv(PROCESSED / f"monthly_{game['appid']}.csv", index=False)
        news.append(n)
        impacts.append(impact)
        baselines.append(baseline)
        counts = n["label"].value_counts()
        print(f"{game['name']}: {len(monthly)} months, {counts.get('major', 0)} major, "
              f"{counts.get('patch', 0)} patch, {len(impact)} update months compared")
    pd.concat(news).to_csv(PROCESSED / "announcements.csv", index=False)
    pd.concat(impacts).to_csv(PROCESSED / "impact.csv", index=False)
    pd.DataFrame(baselines).to_csv(PROCESSED / "baseline.csv", index=False)
    (PROCESSED / "snapshot.txt").write_text(folder.name + "\n")
    make_figures(PROCESSED, ROOT / "report" / "figures")
    print(f"Snapshot {folder.name} processed into {PROCESSED.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
