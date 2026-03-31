import asyncio
import random
import re
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from playwright.async_api import async_playwright
from config import BASE_URL, QUERY, TOTAL_PAGES

ua = UserAgent()

PRICE_RE = re.compile(r"[\d,]+\.\d{2}")

ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")

SEM = asyncio.Semaphore(5)

RATE_LIMIT_MAX_RETRIES = 3
RATE_LIMIT_BASE_DELAY = 30  


def parse_products(html):
    """Parse product listings from raw HTML using BeautifulSoup + regex."""
    soup = BeautifulSoup(html, "lxml")
    items = soup.select('[data-component-type="s-search-result"]')

    results = []

    for item in items:
        asin = item.get("data-asin", "")
        if not asin or not ASIN_RE.match(asin):
            continue

        title_tag = item.select_one("h2 span")
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)

        price_whole = item.select_one(".a-price-whole")
        if not price_whole:
            continue

        price_frac = item.select_one(".a-price-fraction")
        raw_price = f"{price_whole.get_text(strip=True)}.{price_frac.get_text(strip=True) if price_frac else '00'}"

        match = PRICE_RE.search(raw_price)
        if not match:
            continue

        price = float(match.group().replace(",", ""))

        results.append({
            "sku": asin,
            "name": title,
            "price": price
        })

    return results


async def scrape_page(browser, page_num):
    async with SEM:
        context = await browser.new_context(
            user_agent=ua.random
        )

        page = await context.new_page()
        url = BASE_URL.format(query=QUERY, page=page_num)

        print(f"\n🔄 Page {page_num} started")

        success = False

        for attempt in range(RATE_LIMIT_MAX_RETRIES):
            try:
                print(f"Page {page_num} → Attempt {attempt+1}")

                response = await page.goto(url, timeout=60000)
                status = response.status if response else 0

                if status in (429, 503):
                    delay = RATE_LIMIT_BASE_DELAY * (2 ** attempt)
                    print(f"⏳ Page {page_num} rate-limited (HTTP {status}), backing off {delay}s")
                    await asyncio.sleep(delay)
                    continue

                if status >= 400:
                    print(f"⚠️ Page {page_num} returned HTTP {status}")
                    await asyncio.sleep(random.uniform(5, 10))
                    continue

                await page.wait_for_selector(
                    '[data-component-type="s-search-result"]',
                    timeout=15000
                )

                success = True
                break

            except Exception:
                print(f"⚠️ Page {page_num} retry {attempt+1} failed")
                await asyncio.sleep(random.uniform(5, 10))

        if not success:
            print(f"❌ Page {page_num} blocked")
            await page.screenshot(path=f"error_page_{page_num}.png")
            await context.close()
            return []

        await page.mouse.wheel(0, random.randint(1000, 3000))
        await asyncio.sleep(random.uniform(2, 5))

        html = await page.content()
        results = parse_products(html)

        print(f"Page {page_num}/{TOTAL_PAGES} — {len(results)} products extracted")

        await asyncio.sleep(random.uniform(3, 6))

        await context.close()
        return results


async def scrape():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)

        tasks = [
            scrape_page(browser, page_num)
            for page_num in range(1, TOTAL_PAGES + 1)
        ]

        all_results = await asyncio.gather(*tasks)

        await browser.close()

        return [item for sublist in all_results for item in sublist]