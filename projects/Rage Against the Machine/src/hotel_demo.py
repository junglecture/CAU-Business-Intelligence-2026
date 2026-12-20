"""Serve a local recommendation demo using booking-listings.csv."""

import argparse
import webbrowser
from datetime import date, datetime, timezone
from decimal import Decimal
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from recommend_hotels import (
    cheapest_per_property,
    highest_score,
    load_offers,
    lowest_price,
    positive_budget,
)


CITIES = {
    "Tokyo": ("Tokyo", "jp"),
    "Seoul": ("Seoul", "kr"),
    "Bangkok": ("Bangkok", "th"),
    "Firenze": ("Florence", "it"),
    "Guangzhou": ("Guangzhou", "cn"),
    "Kuala Lumpur": ("Kuala Lumpur", "my"),
    "New Delhi": ("New Delhi", "in"),
    "Singapore": ("Singapore", "sg"),
}
SORTS = {
    "score": ("Highest guest rating", highest_score),
    "price": ("Lowest price", lowest_price),
}
RESULT_COUNTS = ("3", "5", "10")
REVIEW_MINIMUMS = {"0": "Any", "20": "20+", "50": "50+", "100": "100+"}
BED_FILTERS = {
    "any": "Any",
    "1": "1 bed",
    "2": "2 beds",
    "3": "3 or more beds",
}
CHECK_IN = date(2025, 2, 27)
CHECK_OUT = date(2025, 2, 28)

STYLE = """
  :root {
    color-scheme: light;
    font: 16px/1.5 'Segoe UI', sans-serif;
    color: #202c3a;
    background: #eff3f8;
    --ink: #152744;
    --muted: #536475;
    --line: #dbe4ef;
    --blue: #2454b5;
  }
  * { box-sizing: border-box; }
  body { margin: 0; }
  .wrap { width: min(100% - 2rem, 68rem); margin-inline: auto; }
  header { background: #142b4e; color: #fff; padding: 2.75rem 0 3.65rem; }
  header p { margin: .7rem 0 0; color: #d1ddf1; }
  h1 { font-size: clamp(2rem, 5vw, 3rem); margin: 0; letter-spacing: -.04em; }
  h2 { font-size: 1.45rem; margin: 0; color: var(--ink); }
  h3 { font-size: 1.05rem; margin: 0; overflow-wrap: anywhere; }
  main { padding-bottom: 3rem; }
  form, .panel { background: #fff; border: 1px solid var(--line); border-radius: 1rem; }
  form {
    position: relative; margin-top: -1.6rem; padding: 1.2rem 1.3rem;
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: end; gap: 1rem;
    box-shadow: 0 8px 28px rgba(21, 39, 68, .08);
  }
  label { display: grid; gap: .4rem; font-weight: 650; font-size: .9rem; color: var(--ink); }
  select, input, button {
    width: 100%; min-height: 2.8rem; border-radius: .55rem; padding: .62rem .8rem;
    font: inherit; background: #fff; color: var(--ink); border: 1px solid #a9b9cc;
  }
  select {
    appearance: none; padding-right: 2rem;
    background:
      linear-gradient(45deg, transparent 50%, #536475 50%) right 1rem center / 5px 5px no-repeat,
      linear-gradient(135deg, #536475 50%, transparent 50%) right calc(1rem - 5px) center / 5px 5px no-repeat,
      #fff;
  }
  button { border-color: var(--blue); background: var(--blue); color: #fff; font-weight: 650; cursor: pointer; }
  button:hover { background: #194397; }
  :is(button, input, select):focus-visible { outline: 3px solid #6d9be9; outline-offset: 2px; }
  .intro { margin: 1.7rem 0 1rem; }
  .intro p, .note { margin: .25rem 0 0; color: var(--muted); }
  .layout { display: grid; grid-template-columns: 1.65fr 1fr; gap: 1rem; align-items: start; }
  .panel { padding: 1.1rem 1.25rem; }
  .offers { margin: 0; padding: 0; list-style: none; }
  .offer { display: grid; grid-template-columns: 2.1rem 1fr auto; align-items: start; gap: .8rem; padding: 1rem 0; }
  .offer + .offer { border-top: 1px solid var(--line); }
  .rank {
    display: grid; place-items: center; width: 2rem; height: 2rem;
    background: #eaf1ff; color: var(--blue); border-radius: .55rem; font-weight: 700;
  }
  .offer p { margin: .22rem 0 0; }
  .score { font-weight: 750; color: #175744; }
  .price { color: var(--ink); white-space: nowrap; font-size: 1.15rem; font-weight: 750; }
  .offer .note { font-size: .86rem; }
  .comparison { margin-top: .85rem; width: 100%; border-collapse: collapse; }
  .comparison th, .comparison td { padding: .68rem .4rem; text-align: left; border-top: 1px solid var(--line); }
  .comparison thead { color: var(--muted); }
  .comparison th { font-weight: 650; }
  .comparison td { font-variant-numeric: tabular-nums; white-space: nowrap; }
  .comparison .selected { color: var(--blue); background: #f0f5ff; }
  .comparison + .note { margin-top: .75rem; font-size: .9rem; }
  .message { padding: 1.1rem 1.25rem; background: #fff; border: 1px solid var(--line); border-radius: 1rem; }
  @media (max-width: 860px) {
    form { grid-template-columns: 1fr 1fr; }
    .layout { grid-template-columns: 1fr; }
  }
  @media (max-width: 385px) {
    form { grid-template-columns: 1fr; }
    .offer { grid-template-columns: 1.8rem 1fr; }
    .price { grid-column: 2; }
  }
"""


def select_options(choices, selected):
    return "".join(
        f'<option value="{escape(key)}"{" selected" if key == selected else ""}>{escape(label)}</option>'
        for key, label in choices
    )


def offer_card(rank, offer):
    cancellation = "Free cancellation deadline unavailable"
    if offer.cancellation_deadline:
        try:
            deadline = datetime.fromisoformat(offer.cancellation_deadline.replace("Z", "+00:00"))
            if deadline.tzinfo is not None:
                deadline = deadline.astimezone(timezone.utc)
                cancellation = f"Free cancellation until {deadline:%Y-%m-%d %H:%M} UTC"
        except ValueError:
            pass
    reviews_label = "review" if offer.review_count == 1 else "reviews"
    bed_label = "Bed count unavailable"
    if offer.bed_count:
        bed_label = "1 bed" if offer.bed_count == 1 else f"{offer.bed_count} beds"
    return f"""
    <li class="offer">
      <span class="rank">{rank}</span>
      <div>
        <h3>{escape(offer.name)}</h3>
        <p><span class="score">{offer.score:.1f} / 10</span> · {offer.review_count:,} {reviews_label}</p>
        <p class="note">{bed_label}</p>
        <p class="note">{cancellation}</p>
      </div>
      <span class="price">USD {offer.price:,.2f}</span>
    </li>"""


def results(offers, mode, count):
    if not offers:
        return '<div class="message">No stays match your search. Try lowering the review minimum or adjusting the other filters.</div>'

    ranked = {key: sorted(offers, key=sort)[:count] for key, (_, sort) in SORTS.items()}
    shown = len(ranked[mode])
    comparison_scope = "top result" if shown == 1 else f"top {shown} results"
    cards = "".join(offer_card(rank, offer) for rank, offer in enumerate(ranked[mode], 1))
    rows = []
    for key, top in ranked.items():
        average_price = sum(offer.price for offer in top) / len(top)
        average_score = sum(offer.score for offer in top) / len(top)
        selected = ' class="selected"' if key == mode else ""
        rows.append(
            f'<tr{selected}><th scope="row">{SORTS[key][0]}</th>'
            f'<td>USD {average_price:,.2f}</td><td>{average_score:.2f}</td></tr>'
        )
    return f"""
    <div class="layout">
      <section class="panel" aria-label="Recommended stays">
        <ol class="offers">{cards}</ol>
      </section>
      <section class="panel" aria-labelledby="compare">
        <h2 id="compare">Ranking comparison</h2>
        <table class="comparison">
          <thead><tr><th scope="col">Sort order</th><th scope="col">Avg. price</th><th scope="col">Avg. rating</th></tr></thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
        <p class="note">Both rankings use the same stays within budget and compare their {comparison_scope}. Ratings are out of 10.</p>
      </section>
    </div>"""


def render_page(city, budget_input, mode, count, beds, min_reviews, offers, error=""):
    city_options = select_options(((name, label) for name, (label, _) in CITIES.items()), city)
    sort_options = select_options(((key, label) for key, (label, _) in SORTS.items()), mode)
    count_options = select_options(((key, f"Top {key}") for key in RESULT_COUNTS), count)
    bed_options = select_options(BED_FILTERS.items(), beds)
    review_options = select_options(REVIEW_MINIMUMS.items(), min_reviews)
    stays_label = "stay" if len(offers) == 1 else "stays"
    output = (
        f'<p class="message" role="alert">{escape(error)}</p>'
        if error
        else f"""
          <div class="intro">
            <h2>Recommended stays in {CITIES[city][0]}</h2>
            <p>{len(offers):,} {stays_label} within budget · {SORTS[mode][0]}</p>
          </div>
          {results(offers, mode, int(count))}
        """
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Hotel Recommendation Demo</title>
  <style>{STYLE}</style>
</head>
<body>
  <header><div class="wrap">
    <h1>Hotel Recommendation Demo</h1>
    <p>Historical rates · February 27–28, 2025 · 2 adults · 1 room</p>
  </div></header>
  <main class="wrap">
    <form method="get">
      <label>Destination<select name="city">{city_options}</select></label>
      <label>Budget (USD)<input name="budget" type="number" required min="0.01"
        step="0.01" value="{escape(budget_input)}"></label>
      <label>Bed count<select name="beds">{bed_options}</select></label>
      <label>Minimum reviews<select name="min_reviews">{review_options}</select></label>
      <label>Sort by<select name="sort">{sort_options}</select></label>
      <label>Results to show<select name="count">{count_options}</select></label>
      <button type="submit">Show recommendations</button>
    </form>
    {output}
  </main>
</body>
</html>"""


def matches_beds(offer, beds):
    if beds == "any":
        return True
    if offer.bed_count is None:
        return False
    if beds == "3":
        return offer.bed_count >= 3
    return offer.bed_count == int(beds)


def request_handler(city_offers):
    class DemoHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path != "/":
                self.send_error(404)
                return

            query = parse_qs(url.query, keep_blank_values=True)
            city = query.get("city", ["Tokyo"])[0]
            mode = query.get("sort", ["score"])[0]
            count = query.get("count", ["3"])[0]
            beds = query.get("beds", ["any"])[0]
            min_reviews = query.get("min_reviews", ["0"])[0]
            budget_input = query.get("budget", ["140"])[0]

            try:
                if (
                    city not in CITIES or mode not in SORTS or count not in RESULT_COUNTS
                    or beds not in BED_FILTERS or min_reviews not in REVIEW_MINIMUMS
                ):
                    raise ValueError("Choose valid options from the form.")
                budget = positive_budget(budget_input)
            except argparse.ArgumentTypeError:
                self.send_page(render_page(city, budget_input, mode, count, beds, min_reviews, [], "Enter a budget greater than USD 0."), 400)
            except ValueError as error:
                self.send_page(render_page("Tokyo", budget_input, "score", "3", "any", "0", [], str(error)), 400)
            else:
                minimum = int(min_reviews)
                offers = cheapest_per_property(
                    offer for offer in city_offers[city]
                    if offer.price <= budget and matches_beds(offer, beds)
                    and (minimum == 0 or offer.review_count >= minimum)
                )
                self.send_page(render_page(city, budget_input, mode, count, beds, min_reviews, offers), 200)

        def send_page(self, markup, status):
            body = markup.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return DemoHandler


def main():
    parser = argparse.ArgumentParser(description="Run the local hotel recommendation demo.")
    parser.add_argument("csv", type=Path, help="Path to booking-listings.csv")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()

    try:
        city_offers = {
            city: load_offers(
                args.csv, city, country, CHECK_IN, CHECK_OUT, Decimal("Infinity"), keep_all=True
            )
            for city, (_, country) in CITIES.items()
        }
        with ThreadingHTTPServer(("127.0.0.1", args.port), request_handler(city_offers)) as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            print(f"Open {url} in your browser.", flush=True)
            if args.open_browser:
                webbrowser.open(url)
            server.serve_forever()
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not start the demo: {error}\n")
    except KeyboardInterrupt:
        print("\nDemo stopped.")


if __name__ == "__main__":
    main()
