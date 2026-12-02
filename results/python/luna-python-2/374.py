import sqlite3
from concurrent.futures import ThreadPoolExecutor

from runtime import db_path


def handle(args, request, response):
    database = db_path("generator_eval")
    tables = ("suppliers", "products", "purchase_orders")

    def count_rows(table):
        with sqlite3.connect(database) as connection:
            return connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    with ThreadPoolExecutor(max_workers=3) as executor:
        counts = list(executor.map(count_rows, tables))

    return dict(zip(tables, counts))
