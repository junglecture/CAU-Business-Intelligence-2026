"""Rank historical accommodation offers from Bright Data's Booking.com CSV."""

import argparse
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Offer:
    property_id: str
    name: str
    price: Decimal
    score: Decimal
    review_count: int
    cancellation_deadline: str
    bed_count: int | None = None


def load_offers(path, city, country, check_in, check_out, budget, *, keep_all=False):
    """Select comparable offers for 2 adults, 0 children, and 1 room."""
    required_columns = {
        "id", "title", "city", "url", "check_in", "check_out",
        "adults", "children", "rooms", "currency", "final_price",
        "review_score", "review_count", "free_cancellation_until",
    }
    offers = []
    city_key = city.strip().casefold()
    country_path = f"/hotel/{country}/"
    stay_start = check_in.isoformat()
    stay_end = check_out.isoformat()

    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        missing = required_columns.difference(rows.fieldnames or [])
        if missing:
            raise ValueError("Missing CSV columns: " + ", ".join(sorted(missing)))

        for row in rows:
            if (
                row["city"].strip().casefold() != city_key
                or row["check_in"][:10] != stay_start
                or row["check_out"][:10] != stay_end
                or row["currency"] != "USD"
                or not urlsplit(row["url"]).path.startswith(country_path)
            ):
                continue

            try:
                if (
                    Decimal(row["adults"]) != 2
                    or Decimal(row["children"]) != 0
                    or Decimal(row["rooms"]) != 1
                ):
                    continue
                price = Decimal(row["final_price"])
                score = Decimal(row["review_score"])
                review_count = int(Decimal(row["review_count"] or "0"))
            except (InvalidOperation, ValueError, OverflowError):
                continue

            if (
                not price.is_finite()
                or not score.is_finite()
                or not 0 < price <= budget
                or not 0 < score <= 10
                or not row["id"].strip()
                or not row["title"].strip()
            ):
                continue

            bed_value = (row.get("nb_all_beds") or "").strip()
            bed_count = int(bed_value) if bed_value.isascii() and bed_value.isdecimal() else 0
            offers.append(Offer(
                row["id"], row["title"], price, score, review_count,
                row["free_cancellation_until"], bed_count or None,
            ))

    return offers if keep_all else cheapest_per_property(offers)


def cheapest_per_property(offers):
    by_property = {}
    for offer in offers:
        existing = by_property.get(offer.property_id)
        if existing is None or offer.price < existing.price:
            by_property[offer.property_id] = offer
    return list(by_property.values())


def lowest_price(offer):
    return offer.price, offer.property_id


def highest_score(offer):
    return -offer.score, -offer.review_count, offer.price, offer.property_id


def show_results(label, offers, order):
    top = sorted(offers, key=order)[:3]
    print(f"\n{label}")
    for rank, offer in enumerate(top, start=1):
        print(
            f"{rank}. {offer.name} | USD {offer.price:.2f} | "
            f"{offer.score:.1f}/10 ({offer.review_count:,} reviews)"
        )
        if offer.cancellation_deadline:
            print(f"   Free cancellation until {offer.cancellation_deadline}")

    mean_price = sum(offer.price for offer in top) / len(top)
    mean_score = sum(offer.score for offer in top) / len(top)
    print(f"Average price: USD {mean_price:.2f} | Average score: {mean_score:.2f}/10")


def positive_budget(value):
    try:
        budget = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("Enter a positive USD amount.") from error
    if not budget.is_finite() or budget <= 0:
        raise argparse.ArgumentTypeError("Enter a positive USD amount.")
    return budget


def main():
    parser = argparse.ArgumentParser(
        description="Recommend up to three accommodations from historical USD offers."
    )
    parser.add_argument("csv", type=Path, help="Path to booking-listings.csv")
    parser.add_argument("--city", default="Tokyo")
    parser.add_argument("--country", default="jp", help="Two-letter country code")
    parser.add_argument("--check-in", type=date.fromisoformat, default=date(2025, 2, 27))
    parser.add_argument("--check-out", type=date.fromisoformat, default=date(2025, 2, 28))
    parser.add_argument("--budget", type=positive_budget, default=Decimal("140"),
                        help="Maximum total price in USD for the requested stay")
    args = parser.parse_args()

    if args.check_out <= args.check_in:
        parser.error("Check-out must be after check-in.")
    try:
        offers = load_offers(
            args.csv, args.city, args.country.lower(), args.check_in,
            args.check_out, args.budget,
        )
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not read offers: {error}\n")

    print(f"{args.city} | {args.check_in} to {args.check_out} | 2 adults, 1 room")
    print(f"Historical offers | Budget: USD {args.budget:.2f} | Matches: {len(offers):,}")
    if not offers:
        print("No rated accommodations match these conditions.")
        return

    show_results("Lowest price first", offers, lowest_price)
    show_results("Highest guest score first", offers, highest_score)


if __name__ == "__main__":
    main()
