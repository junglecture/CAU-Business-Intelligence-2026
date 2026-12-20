"""Copy site/data.json into site/index.html so the page also works as a single file
(opened by double-click, or uploaded somewhere without data.json next to it).

Run after 04_match_and_score.py:  python tools/embed_data.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

html_path = C.SITE / "index.html"
data = json.loads((C.SITE / "data.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = html_path.read_text(encoding="utf-8")
html, n = re.subn(r'(<script type="application/json" id="embedded-data">).*?(</script>)',
                  lambda m: m.group(1) + blob + m.group(2), html, flags=re.S)
if n != 1:
    sys.exit("Could not find the embedded-data block in site/index.html")
html_path.write_text(html, encoding="utf-8")
print(f"Embedded {len(blob):,} characters of data into {html_path}")
