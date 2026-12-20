"""Place list and title matching.

A video belongs to a place when its title names that place (proposal slide 6:
"Place names come from video titles, not comment text"). Titles that name
two or more different places are left out, so every comment has one place.
"""
import csv
import html
import re
import unicodedata
from dataclasses import dataclass, field

SEARCH_LANGS = ("en", "zh", "ja", "vi", "ko")

HAN_KANA = re.compile(r"[぀-ヿㇰ-ㇿ㐀-䶿一-鿿豈-﫿]")
HANGUL = re.compile(r"[가-힣ᄀ-ᇿ㄰-㆏]")
LATIN_WORD = r"0-9a-zÀ-ɏḀ-ỿ"


def normalize(text):
    text = unicodedata.normalize("NFKC", html.unescape(text or "")).casefold()
    text = re.sub(r"[-_·・‧/|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


@dataclass
class Place:
    name: str
    queries: dict
    aliases: list = field(default_factory=list)
    patterns: list = field(default_factory=list)  # (kind, compiled regex)


def _compile(alias):
    norm = normalize(alias)
    if not norm:
        return None
    if HAN_KANA.search(norm) and not HANGUL.search(norm):
        # Chinese / Japanese: no spaces between words, match on the title with spaces removed
        return "nospace", re.compile(re.escape(norm.replace(" ", "")))
    if HANGUL.search(norm):
        # Korean: must start a word, particles may follow (명동에서), so 설명동영상 does not match 명동
        body = re.escape(norm).replace(r"\ ", r"\s?")
        return "spaced", re.compile(r"(?<![가-힣])" + body)
    body = re.escape(norm).replace(r"\ ", r"\s?")
    return "spaced", re.compile(rf"(?<![{LATIN_WORD}]){body}(?![{LATIN_WORD}])")


def load_places(path):
    places = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = row["place"].strip()
            queries = {lang: row.get(f"name_{lang}", "").strip() for lang in SEARCH_LANGS}
            queries = {k: v for k, v in queries.items() if v}
            aliases = list(queries.values()) + [a.strip() for a in row.get("aliases", "").split("|") if a.strip()]
            aliases = list(dict.fromkeys(aliases))
            patterns = [p for p in (_compile(a) for a in aliases) if p]
            places.append(Place(name, queries, aliases, patterns))
    return places


def match_places(places, title):
    """Return the places a title names. A match inside a longer match of another place does not
    count, so "Lotte World Tower" is only Lotte World Tower, not also Lotte World."""
    spaced = normalize(title)
    texts = {"spaced": spaced, "nospace": spaced.replace(" ", "")}
    spans = []
    for place in places:
        for kind, rx in place.patterns:
            for m in rx.finditer(texts[kind]):
                spans.append((kind, m.start(), m.end(), place.name))
    found = set()
    for kind, s, e, name in spans:
        inside_other = any(
            k == kind and n != name and s2 <= s and e <= e2 and (e2 - s2) > (e - s)
            for k, s2, e2, n in spans
        )
        if not inside_other:
            found.add(name)
    return sorted(found)
