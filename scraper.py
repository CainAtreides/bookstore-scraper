"""
scraper.py — Scrapes the full catalogue of books.toscrape.com.

Iterates every category and every paginated page of that category,
extracting for each book:
  - title         : full book title
  - price         : price in GBP as a float (e.g. 12.99)
  - rating        : star rating as an integer 1–5
  - availability  : availability string (e.g. "In stock")
  - category      : genre / category name from the sidebar

Results are written to output/books.csv with a header row.

Usage
-----
    python3 scraper.py

Requirements
------------
    pip install requests beautifulsoup4
"""

import csv
import re
import time
import warnings
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

# Suppress LibreSSL/urllib3 version mismatch noise on macOS
warnings.filterwarnings("ignore")

BASE_URL = "http://books.toscrape.com"
DELAY = 0.5  # seconds between requests (polite crawling)

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

OUTPUT_DIR = Path("output")
OUTPUT_FILE = OUTPUT_DIR / "books.csv"
FIELDNAMES = ["title", "price", "rating", "availability", "category"]


def get_soup(session: requests.Session, url: str) -> Optional[BeautifulSoup]:
    """GET *url* and return a parsed BeautifulSoup tree, or None on error.

    Any network or HTTP error is caught and printed as a warning so the
    caller can decide to skip the page rather than crash.
    """
    try:
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "html.parser")
    except requests.RequestException as exc:
        print(f"  WARNING: could not fetch {url} — {exc}")
        return None


def parse_price(raw: str) -> float:
    """Extract the numeric portion from a price string such as '£12.99'.

    Uses a regex so encoding artifacts (e.g. 'Â£') are safely ignored.
    Returns 0.0 if no number is found.
    """
    match = re.search(r"[\d.]+", raw)
    return float(match.group()) if match else 0.0


def parse_books(soup: BeautifulSoup, category: str) -> list[dict]:
    """Parse every book listing on a single catalogue page.

    Args:
        soup:     Parsed HTML of the listing page.
        category: Category name to attach to each book record.

    Returns:
        List of dicts with keys matching FIELDNAMES.
    """
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"]
        price = parse_price(article.select_one("p.price_color").text)
        rating_word = article.select_one("p.star-rating")["class"][1]
        rating = RATING_WORDS.get(rating_word, 0)
        availability = article.select_one("p.availability").text.strip()
        books.append({
            "title": title,
            "price": price,
            "rating": rating,
            "availability": availability,
            "category": category,
        })
    return books


def scrape_category(
    session: requests.Session,
    name: str,
    start_url: str,
    writer: csv.DictWriter,
) -> int:
    """Scrape all paginated pages of one category, writing rows as they arrive.

    Args:
        session:   Shared requests Session.
        name:      Human-readable category name for progress output.
        start_url: URL of the first page of this category.
        writer:    Open CSV DictWriter to write rows into.

    Returns:
        Total number of books scraped from this category.
    """
    url = start_url
    page_num = 1
    total = 0

    while url:
        print(f"  [{name}] page {page_num} — {url}")
        soup = get_soup(session, url)
        time.sleep(DELAY)

        if soup is None:
            print(f"  WARNING: skipping page {page_num} of '{name}' due to fetch error")
            break

        books = parse_books(soup, name)
        writer.writerows(books)
        total += len(books)

        # Follow the "next" button if present; resolve relative href
        next_btn = soup.select_one("li.next a")
        if next_btn:
            base = url.rsplit("/", 1)[0]
            url = f"{base}/{next_btn['href']}"
            page_num += 1
        else:
            url = None

    return total


def get_categories(session: requests.Session) -> list[tuple[str, str]]:
    """Scrape the sidebar navigation to discover all category names and URLs.

    Skips the top-level "Books" link; returns only leaf category entries.

    Returns:
        List of (category_name, absolute_url) tuples.
    """
    soup = get_soup(session, BASE_URL)
    if not soup:
        raise RuntimeError("Could not load the home page to discover categories.")
    links = soup.select("ul.nav-list li ul li a")
    return [
        (link.text.strip(), BASE_URL + "/" + link["href"])
        for link in links
    ]


def main() -> None:
    """Discover all categories, scrape every page, and write output/books.csv."""
    OUTPUT_DIR.mkdir(exist_ok=True)

    session = requests.Session()
    session.headers["User-Agent"] = "bookstore-scraper/1.0 (educational)"

    print("Fetching category list…")
    categories = get_categories(session)
    print(f"Found {len(categories)} categories.\n")

    grand_total = 0
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        for idx, (name, url) in enumerate(categories, 1):
            print(f"[{idx}/{len(categories)}] {name}")
            count = scrape_category(session, name, url, writer)
            grand_total += count
            print(f"  → {count} books\n")

    print(f"Complete — {grand_total} books written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
