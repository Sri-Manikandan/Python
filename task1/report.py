import csv
import os
from datetime import datetime

def generate(old, new):
    changes = []

    for sku, item in new.items():
        if sku in old:
            old_price = old[sku]["price"]
            new_price = item["price"]

            if old_price != new_price:
                change = ((new_price - old_price) / old_price) * 100

                changes.append([
                    item["name"],
                    old_price,
                    new_price,
                    f"{change:.1f}%"
                ])

    if not changes:
        print("No price changes detected")
        return

    os.makedirs("reports", exist_ok=True)
    filename = f"reports/{datetime.now().date()}.csv"

    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Product", "Old Price", "New Price", "Change"])
        writer.writerows(changes)

    print("\n=== Price Change Report ===")
    print("+-------------------------------+-----------+-----------+--------+")

    for row in changes:
        print(f"| {row[0][:30]:30} | {row[1]:9} | {row[2]:9} | {row[3]:6} |")

    print("+-------------------------------+-----------+-----------+--------+")
    print(f"{len(changes)} price changes detected. Report saved to {filename}")