import sqlite3
from concurrent.futures import ThreadPoolExecutor

from runtime import db_path

TABLES = ("suppliers", "products", "purchase_orders")


def _count_rows(table):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(f'SELECT COUNT(*) FROM "{table}"')
        return cursor.fetchone()[0]
    finally:
        conn.close()


def handle(args, request, response):
    with ThreadPoolExecutor(max_workers=3) as executor:
        counts = list(executor.map(_count_rows, TABLES))
    return dict(zip(TABLES, counts))
