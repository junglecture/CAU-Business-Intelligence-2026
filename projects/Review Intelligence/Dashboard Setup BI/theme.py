"""Look and feel of the dashboard: one CSS block and small HTML component builders.

All text that comes from the data (review titles, words, category names) is escaped with html.escape,
so a review containing <script> can never inject markup into the page.
Streamlit's markdown treats blank lines and 4-space indents as code, so every snippet is flattened to one line.
"""
import html
import re

CYAN, CORAL, AMBER, BLUE, VIOLET, TEAL = "#22d3ee", "#ff4d6d", "#fbbf24", "#3b82f6", "#8b5cf6", "#2dd4bf"


def _flat(s):
    return "".join(line.strip() for line in s.splitlines())


def esc(x):
    return html.escape(str(x), quote=True)


def md_inline(s):
    """Tiny markdown -> HTML for the generated recommendation strings (**bold**, *italic*); input is escaped first."""
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');
:root{--bg:#050a18;--panel:rgba(14,26,56,.62);--line:rgba(94,129,200,.22);--txt:#e6f0ff;--mut:#7f93b8;
--cyan:#22d3ee;--coral:#ff4d6d;--amber:#fbbf24;--blue:#3b82f6;--violet:#8b5cf6;--teal:#2dd4bf;}
html,body,[class*="css"],.stApp{font-family:'Space Grotesk','Inter','Segoe UI',sans-serif;}
.stApp{background:
 radial-gradient(1100px 520px at 12% -8%,rgba(34,211,238,.13),transparent 60%),
 radial-gradient(900px 520px at 100% 0%,rgba(139,92,246,.14),transparent 60%),
 radial-gradient(800px 600px at 60% 115%,rgba(59,130,246,.12),transparent 60%),
 linear-gradient(rgba(94,129,200,.05) 1px,transparent 1px) 0 0/44px 44px,
 linear-gradient(90deg,rgba(94,129,200,.05) 1px,transparent 1px) 0 0/44px 44px,var(--bg);}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stDeployButton"],footer,#MainMenu{display:none !important;}
.block-container{padding-top:1.6rem;padding-bottom:3rem;max-width:1560px;}
h1,h2,h3{letter-spacing:-.01em;}
/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#07122b 0%,#050a18 100%);border-right:1px solid var(--line);
 box-shadow:6px 0 40px rgba(34,211,238,.06);}
.brand{position:relative;overflow:hidden;padding:16px 16px 14px;border-radius:16px;border:1px solid rgba(34,211,238,.35);
 background:linear-gradient(135deg,rgba(34,211,238,.16),rgba(139,92,246,.18));margin-bottom:6px;}
.brand:after{content:"";position:absolute;inset:-60% -30% auto auto;width:180px;height:180px;border-radius:50%;
 background:radial-gradient(circle,rgba(34,211,238,.35),transparent 70%);}
.brand .logo{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:10px;
 background:linear-gradient(135deg,#22d3ee,#8b5cf6);font-size:18px;margin-right:10px;box-shadow:0 0 18px rgba(34,211,238,.55);}
.brand b{font-size:1.12rem;color:#fff;vertical-align:middle;}
.brand span.sub{display:block;margin-top:8px;font-size:.74rem;color:#a9bde6;letter-spacing:.04em;}
.side-label{font-size:.68rem;letter-spacing:.16em;color:var(--mut);margin:18px 0 6px;font-family:'JetBrains Mono',monospace;}
[data-testid="stSidebar"] [role="radiogroup"]{gap:4px;}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:9px 12px;border-radius:12px;border:1px solid transparent;
 transition:all .18s ease;width:100%;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(34,211,238,.08);border-color:rgba(34,211,238,.25);
 transform:translateX(3px);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
 background:linear-gradient(90deg,rgba(34,211,238,.22),rgba(139,92,246,.12));border-color:rgba(34,211,238,.55);
 box-shadow:0 0 22px rgba(34,211,238,.18),inset 0 0 0 1px rgba(34,211,238,.12);}
.sys{font-family:'JetBrains Mono',monospace;font-size:.72rem;line-height:1.7;color:#9fb4dd;padding:12px 14px;border-radius:12px;
 border:1px dashed rgba(94,129,200,.35);background:rgba(8,16,38,.6);}
.sys b{color:var(--cyan);font-weight:600;}
/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;padding:22px 26px 20px;border-radius:20px;border:1px solid var(--line);margin-bottom:18px;
 background:linear-gradient(120deg,rgba(14,26,56,.85),rgba(20,24,64,.65));animation:fadeUp .6s ease both;}
.hero:before{content:"";position:absolute;left:0;right:0;top:0;height:2px;
 background:linear-gradient(90deg,transparent,var(--cyan),var(--violet),var(--coral),transparent);background-size:200% 100%;
 animation:scan 4s linear infinite;}
.hero:after{content:"";position:absolute;right:-60px;top:-80px;width:300px;height:300px;border-radius:50%;
 background:radial-gradient(circle,rgba(139,92,246,.28),transparent 70%);pointer-events:none;}
.hero h1{margin:0;font-size:2.15rem;font-weight:700;line-height:1.15;background:linear-gradient(90deg,#fff 10%,#9be7ff 55%,#c4b5fd);
 -webkit-background-clip:text;background-clip:text;color:transparent;}
.hero p{margin:6px 0 12px;color:#a9bde6;font-size:.95rem;}
.chip{display:inline-flex;align-items:center;gap:7px;margin:0 8px 6px 0;padding:5px 12px;border-radius:999px;font-size:.72rem;
 font-family:'JetBrains Mono',monospace;letter-spacing:.05em;border:1px solid rgba(34,211,238,.35);background:rgba(34,211,238,.08);color:#bdf3ff;}
.chip.v{border-color:rgba(139,92,246,.45);background:rgba(139,92,246,.12);color:#ddd2ff;}
.chip.a{border-color:rgba(251,191,36,.45);background:rgba(251,191,36,.10);color:#ffe9a8;}
.dot{width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 0 0 rgba(52,211,153,.7);animation:pulse 1.8s infinite;}
/* ---------- kpi ---------- */
.kpi{position:relative;overflow:hidden;padding:16px 18px 14px;border-radius:18px;border:1px solid var(--line);background:var(--panel);
 backdrop-filter:blur(10px);transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease;animation:fadeUp .6s ease both;min-height:150px;}
.kpi:hover{transform:translateY(-4px);border-color:var(--accent);box-shadow:0 12px 40px -12px var(--accent);}
.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent);box-shadow:0 0 16px var(--accent);}
.kpi .top{display:flex;align-items:center;justify-content:space-between;}
.kpi .lab{font-size:.68rem;letter-spacing:.14em;color:var(--mut);font-family:'JetBrains Mono',monospace;text-transform:uppercase;}
.kpi .ico{width:30px;height:30px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:15px;
 background:color-mix(in srgb,var(--accent) 18%,transparent);box-shadow:0 0 14px color-mix(in srgb,var(--accent) 35%,transparent);}
.kpi .val{font-size:clamp(1.2rem,1.7vw,1.85rem);white-space:nowrap;font-weight:700;color:#fff;margin:10px 0 2px;line-height:1.1;text-shadow:0 0 22px color-mix(in srgb,var(--accent) 55%,transparent);}
.kpi .val small{font-size:1rem;color:var(--mut);font-weight:500;}
.kpi .sub{font-size:.78rem;color:var(--mut);}
.kpi .sub em{font-style:normal;color:var(--accent);font-weight:600;}
.kpi .bar{height:5px;border-radius:99px;background:rgba(127,147,184,.18);margin-top:10px;overflow:hidden;}
.kpi .bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--accent),#fff);box-shadow:0 0 10px var(--accent);}
/* ---------- panels ---------- */
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:18px;background:var(--panel);border:1px solid var(--line);
 backdrop-filter:blur(10px);box-shadow:0 10px 40px -20px rgba(0,0,0,.8);}
.ptitle{display:flex;align-items:center;gap:10px;margin:0 0 4px;font-weight:600;color:#fff;font-size:1rem;}
.ptitle:before{content:"";width:8px;height:8px;border-radius:2px;background:var(--cyan);box-shadow:0 0 12px var(--cyan);transform:rotate(45deg);}
.ptag{margin-left:auto;font-size:.66rem;letter-spacing:.12em;color:var(--mut);font-family:'JetBrains Mono',monospace;font-weight:400;}
.pcap{font-size:.78rem;color:var(--mut);margin:0 0 6px;}
/* ---------- metric rows ---------- */
.mrow{display:flex;align-items:center;gap:12px;margin:11px 0;font-size:.88rem;}
.mrow .n{width:92px;color:#b9c9e8;}
.mrow .t{flex:1;height:8px;border-radius:99px;background:rgba(127,147,184,.16);overflow:hidden;}
.mrow .t i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--c),#fff);box-shadow:0 0 12px var(--c);}
.mrow .v{width:54px;text-align:right;font-family:'JetBrains Mono',monospace;color:#fff;font-weight:600;}
/* ---------- insights / reviews ---------- */
.ins{display:flex;gap:12px;padding:10px 12px;margin:8px 0;border-radius:12px;font-size:.84rem;line-height:1.45;color:#cfdcf6;
 background:rgba(8,16,38,.55);border:1px solid rgba(94,129,200,.18);transition:border-color .2s ease,transform .2s ease;}
.ins:hover{border-color:rgba(34,211,238,.5);transform:translateX(3px);}
.ins .i{flex:0 0 26px;height:26px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:13px;
 background:rgba(34,211,238,.14);}
.ins b{color:#fff;}
.rev{padding:12px 14px;margin:9px 0;border-radius:14px;background:rgba(8,16,38,.6);border:1px solid rgba(255,77,109,.28);
 border-left:3px solid var(--coral);animation:fadeUp .5s ease both;}
.rev .h{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:.72rem;color:var(--mut);font-family:'JetBrains Mono',monospace;}
.rev .h .tag{padding:2px 8px;border-radius:99px;background:rgba(255,77,109,.14);color:#ffb3c1;}
.rev .h .star{color:var(--amber);}
.rev .ti{margin:6px 0 2px;color:#fff;font-weight:600;font-size:.92rem;}
.rev .tx{color:#b9c9e8;font-size:.82rem;line-height:1.45;}
/* ---------- verdict / chips ---------- */
.verdict{display:flex;align-items:center;justify-content:center;gap:10px;padding:11px 14px;border-radius:14px;font-weight:700;
 letter-spacing:.08em;font-size:.9rem;text-align:center;}
.verdict[data-verdict="not"]{color:#ffd0d9;background:rgba(255,77,109,.14);border:1px solid rgba(255,77,109,.6);box-shadow:0 0 28px rgba(255,77,109,.25);}
.verdict[data-verdict="rec"]{color:#c8f8ff;background:rgba(34,211,238,.12);border:1px solid rgba(34,211,238,.6);box-shadow:0 0 28px rgba(34,211,238,.22);}
.chips{margin-top:6px;}
.wchip{display:inline-block;margin:3px 5px 3px 0;padding:3px 10px;border-radius:8px;font-size:.74rem;font-family:'JetBrains Mono',monospace;}
.wchip.n{background:rgba(255,77,109,.14);color:#ffb3c1;border:1px solid rgba(255,77,109,.35);}
.wchip.p{background:rgba(34,211,238,.12);color:#b6f1fb;border:1px solid rgba(34,211,238,.35);}
/* ---------- widgets ---------- */
.stTextArea textarea,.stTextInput input{background:rgba(6,12,30,.85) !important;border:1px solid rgba(94,129,200,.35) !important;
 border-radius:12px !important;color:var(--txt) !important;}
.stTextArea textarea:focus,.stTextInput input:focus{border-color:var(--cyan) !important;box-shadow:0 0 0 2px rgba(34,211,238,.25) !important;}
.stButton>button{border-radius:12px;border:1px solid rgba(34,211,238,.45);background:linear-gradient(135deg,rgba(34,211,238,.18),rgba(139,92,246,.18));
 color:#fff;transition:all .18s ease;}
.stButton>button:hover{border-color:var(--cyan);box-shadow:0 0 22px rgba(34,211,238,.35);transform:translateY(-1px);color:#fff;}
.stTabs [data-baseweb="tab-list"]{gap:6px;}
.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;padding:8px 14px;}
.stTabs [aria-selected="true"]{background:rgba(34,211,238,.10);}
h2,h3{color:#fff;}
@keyframes fadeUp{from{opacity:0;transform:translateY(12px);}to{opacity:1;transform:none;}}
@keyframes scan{from{background-position:0 0;}to{background-position:200% 0;}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(52,211,153,.7);}70%{box-shadow:0 0 0 9px rgba(52,211,153,0);}100%{box-shadow:0 0 0 0 rgba(52,211,153,0);}}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important;}}
"""


def css():
    return "<style>" + CSS + "</style>"


def hero(title, subtitle, thr, source_ok=True, n_test=0):
    return _flat(f"""
    <div class="hero">
      <h1>{esc(title)}</h1>
      <p>{esc(subtitle)}</p>
      <span class="chip"><span class="dot"></span>MODEL ONLINE</span>
      <span class="chip v">TF-IDF + LOGISTIC REGRESSION</span>
      <span class="chip a">THRESHOLD {thr:.2f}</span>
      <span class="chip">TEST SET n={n_test:,}</span>
    </div>""")


def kpi(icon, label, value, sub="", accent=CYAN, pct=None, delay=0.0):
    bar = f'<div class="bar"><i style="width:{max(0, min(100, pct)):.0f}%"></i></div>' if pct is not None else ""
    return _flat(f"""
    <div class="kpi" style="--accent:{accent};animation-delay:{delay:.2f}s">
      <div class="top"><span class="lab">{esc(label)}</span><span class="ico">{icon}</span></div>
      <div class="val">{value}</div>
      <div class="sub">{sub}</div>{bar}
    </div>""")


def panel_title(text, tag=""):
    t = f'<span class="ptag">{esc(tag)}</span>' if tag else ""
    return f'<div class="ptitle">{esc(text)}{t}</div>'


def caption(text):
    return f'<div class="pcap">{esc(text)}</div>'


def metric_rows(m):
    """m: ordered mapping name -> value in [0,1]."""
    colors = [CYAN, BLUE, TEAL, VIOLET, AMBER]
    rows = "".join(
        f'<div class="mrow" style="--c:{colors[i % 5]}"><span class="n">{esc(k)}</span>'
        f'<span class="t"><i style="width:{max(0, min(1, v)) * 100:.1f}%"></i></span><span class="v">{v:.3f}</span></div>'
        for i, (k, v) in enumerate(m.items()))
    return rows


def insights(items):
    icons = ["🎯", "📉", "🔎", "🧵", "⚙️", "⚠️", "💡"]
    return "".join(f'<div class="ins"><span class="i">{icons[i % len(icons)]}</span><span>{md_inline(t)}</span></div>'
                   for i, t in enumerate(items))


def review_cards(df, n=4, max_chars=170):
    out = []
    for _, r in df.head(n).iterrows():
        txt = str(r.get("Review Text", "")) if str(r.get("Review Text", "")) != "nan" else ""
        txt = txt if len(txt) <= max_chars else txt[:max_chars].rsplit(" ", 1)[0] + "…"
        title = r.get("Title", "")
        title = "" if str(title) == "nan" else title
        stars = "★" * int(r.get("Rating", 0)) + "☆" * (5 - int(r.get("Rating", 0)))
        helpful = int(r.get("Positive Feedback Count", 0))
        out.append(f'<div class="rev"><div class="h"><span class="tag">{esc(r.get("Class Name", ""))}</span>'
                   f'<span class="star">{stars}</span><span>👍 {helpful} found helpful</span></div>'
                   f'<div class="ti">{esc(title)}</div><div class="tx">{esc(txt)}</div></div>')
    return "".join(out)


def verdict(flagged, p, thr):
    if flagged:
        return f'<div class="verdict" data-verdict="not">⚠ PREDICTED: NOT RECOMMENDED · {p:.1%}</div>'
    return f'<div class="verdict" data-verdict="rec">✔ PREDICTED: RECOMMENDED · {1 - p:.1%} confidence</div>'


def word_chips(words, k=5):
    """words: DataFrame term/contribution sorted descending (positive = toward not recommended)."""
    neg = words[words["contribution"] > 0].head(k)
    pos = words[words["contribution"] < 0].tail(k).iloc[::-1]
    h = "".join(f'<span class="wchip n">{esc(t)}</span>' for t in neg["term"])
    h += "".join(f'<span class="wchip p">{esc(t)}</span>' for t in pos["term"])
    return f'<div class="chips">{h}</div>'


def sidebar_brand():
    return _flat("""
    <div class="brand"><span class="logo">🛍️</span><b>Review Intelligence</b>
      <span class="sub">E-COMMERCE CLOTHING · BI TEAM PROJECT</span></div>""")


def side_label(text):
    return f'<div class="side-label">{esc(text)}</div>'


def sidebar_status(source, n):
    src = "saved team model" if "team_model" in source else "retrained fallback"
    return _flat(f"""
    <div class="sys">MODEL&nbsp;&nbsp;<b>TF-IDF + LR</b><br>SOURCE&nbsp;<b>{esc(src)}</b><br>
    TEST SET&nbsp;<b>{n:,}</b> reviews<br>POSITIVE CLASS&nbsp;<b>not recommended</b></div>""")
