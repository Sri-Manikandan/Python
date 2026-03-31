import sqlite3
import os
from config import DB_PATH

def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def create_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        sku TEXT PRIMARY KEY,
        name TEXT,
        price REAL,
        updated_at TEXT
    )
    """)

    conn.commit()
    conn.close()

def upsert(product):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO products (sku, name, price, updated_at)
    VALUES (?, ?, ?, datetime('now'))
    ON CONFLICT(sku) DO UPDATE SET
        price=excluded.price,
        updated_at=datetime('now')
    """, (product["sku"], product["name"], product["price"]))

    conn.commit()
    conn.close()

def fetch_all():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT sku, name, price FROM products")
    rows = cursor.fetchall()

    conn.close()

    return {r[0]: {"name": r[1], "price": r[2]} for r in rows}