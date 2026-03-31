# Amazon Price Tracker

A Python-based web scraper that tracks product prices on Amazon India, stores them in a local SQLite database, and generates price change reports.

## Features

- **Async Web Scraping** -- Uses Playwright to scrape Amazon India search results across multiple pages concurrently
- **Anti-Detection** -- Rotates user agents, simulates human scrolling behavior, and adds random delays between requests
- **Retry Logic** -- Automatically retries failed page loads up to 3 times with backoff delays
- **Rate-Limit Handling** -- Detects HTTP 429/503 responses and applies exponential backoff before retrying
- **BeautifulSoup + lxml Parsing** -- Extracts product data from rendered HTML using CSS selectors via BeautifulSoup with the lxml parser
- **Regex Extraction** -- Validates ASIN format and extracts prices using regular expressions
- **Concurrency Control** -- Limits parallel page scraping with a semaphore (max 5 concurrent pages)
- **SQLite Storage** -- Stores product data (SKU, name, price) with upsert logic to avoid duplicates
- **Price Change Detection** -- Compares current prices against previously stored data to detect changes
- **CSV Reports** -- Generates daily CSV reports with old price, new price, and percentage change
- **Console Output** -- Prints a formatted price change table directly in the terminal

## Prerequisites

- Python 3.9+
- Playwright browsers installed

## Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd task1
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # macOS/Linux
   .venv\Scripts\activate           # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**

   ```bash
   playwright install chromium
   ```

## Usage

Run the scraper:

```bash
python main.py
```

The scraper will:

1. Search Amazon India for the configured query (default: "headphones")
2. Scrape product listings across 5 pages
3. Save/update products in `data/products.db`
4. Generate a price change report in `reports/YYYY-MM-DD.csv` (if changes are detected)

## Configuration

Edit `config.py` to customize:

| Parameter    | Default                                            | Description                        |
| ------------ | -------------------------------------------------- | ---------------------------------- |
| `QUERY`      | `"headphones"`                                     | Amazon search keyword              |
| `TOTAL_PAGES`| `5`                                                | Number of search result pages      |
| `DELAY_MIN`  | `2`                                                | Minimum delay between actions (s)  |
| `DELAY_MAX`  | `5`                                                | Maximum delay between actions (s)  |
| `DB_PATH`    | `"data/products.db"`                               | SQLite database file path          |

## Project Structure

```
task1/
├── main.py            # Entry point -- orchestrates scraping, storage, and reporting
├── scraper.py         # Playwright-based async scraper with retry and anti-detection
├── db.py              # SQLite database operations (create, upsert, fetch)
├── report.py          # Price change detection and CSV report generation
├── config.py          # Scraper configuration (query, pages, delays, DB path)
├── utils.py           # Utility functions (random delay helper)
├── requirements.txt   # Python dependencies
├── data/              # SQLite database storage
└── reports/           # Generated CSV price change reports
```
