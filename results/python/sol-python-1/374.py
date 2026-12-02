import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

from runtime import db_path


def _count_rows(database, table):
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]


def handle(args, request, response):
    database = db_path("generator_eval")
    tables = ("suppliers", "products", "purchase_orders")
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            table: executor.submit(_count_rows, database, table)
            for table in tables
        }
        return {table: future.result() for table, future in futures.items()}
