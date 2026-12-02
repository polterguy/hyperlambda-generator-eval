import sqlite3
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


def _count_rows(db_file, table):
    conn = sqlite3.connect(db_file)
    try:
        cur = conn.execute(f"SELECT COUNT(*) FROM {table}")
        return cur.fetchone()[0]
    finally:
        conn.close()


def handle(args, request, response):
    db_file = db_path("generator_eval")
    tables = ("suppliers", "products", "purchase_orders")

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(_count_rows, db_file, table) for table in tables]
        counts = [future.result() for future in futures]

    return dict(zip(tables, counts))
