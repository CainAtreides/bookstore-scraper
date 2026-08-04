# bookstore-scraper

> **Full-catalog web scraper: 1,000 products across 50 categories → clean CSV**

---

## What it does

`scraper.py` crawls every page of [books.toscrape.com](http://books.toscrape.com) — a public scraping sandbox built for exactly this kind of practice — and extracts five fields for each of the 1,000 books in the catalogue:

| Field | Description |
|---|---|
| `title` | Full book title |
| `price` | Price in GBP as a float (e.g. `12.99`) |
| `rating` | Star rating as an integer 1–5 |
| `availability` | Stock status (e.g. `In stock`) |
| `category` | Genre / category (50 total) |

Results land in **`output/books.csv`** with a header row and zero missing fields.

> **Real-world applicability:** the same pattern — paginated listing pages, category navigation, structured field extraction — applies directly to business directories, product catalogues, real-estate listing sites, and any other multi-page catalogue with a consistent HTML structure.

---

## Sample output

| title | price | rating | availability | category |
|---|---|---|---|---|
| It's Only the Himalayas | 45.17 | 2 | In stock | Travel |
| Sharp Objects | 47.82 | 4 | In stock | Mystery |
| Tipping the Velvet | 53.74 | 1 | In stock | Historical Fiction |

---

## Features

- **Single file** — everything in `scraper.py`, no project scaffolding required
- **Minimal dependencies** — only `requests` and `beautifulsoup4`
- **Polite rate limiting** — 0.5 s delay between every request
- **Progress logging** — prints each category and page number as it goes
- **Resilient error handling** — failed pages are skipped with a warning; the run never crashes
- **Validated output** — 1,000 rows, 5 fields, zero missing values confirmed on every run

---

## How to run

```bash
pip install requests beautifulsoup4
python3 scraper.py
```

> The script takes **2–3 minutes** to complete due to the polite 0.5 s delay between requests. Progress is printed to stdout as each page is scraped.

Output is written to `output/books.csv` (the `output/` directory is created automatically).
