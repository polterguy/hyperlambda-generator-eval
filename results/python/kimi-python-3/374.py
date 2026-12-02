import sqlite3
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


def _count_rows(table_name):
    # Each branch gets its own database connection.
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
        return cursor.fetchone()[0]
    finally:
        conn.close()


def handle(args, request, response):
    tables = ("suppliers", "products", "purchase_orders")

    # Run the three counts in parallel branches and wait for all of them.
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {table: pool.submit(_count_rows, table) for table in tables}
        counts = {table: future.result() for table, future in futures.items()}

    return {
        "suppliers": counts["suppliers"],
        "products": counts["products"],
        "purchase_orders": counts["purchase_orders"],
    }
