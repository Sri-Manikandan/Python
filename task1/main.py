import asyncio
from scraper import scrape
from db import create_table, upsert, fetch_all
from report import generate
from datetime import datetime

async def run():
    print(f"[{datetime.now()}] Scraper started — target: Amazon")

    create_table()

    old_data = fetch_all()

    products = await scrape()

    new_data = {}

    for p in products:
        upsert(p)
        new_data[p["sku"]] = p

    print(f"[{datetime.now()}] Total: {len(products)} products saved to DB")

    generate(old_data, new_data)


if __name__ == "__main__":
    asyncio.run(run())