from concurrent.futures import ThreadPoolExecutor
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    tables = ("suppliers", "products", "purchase_orders")

    def count_rows(table):
        connection = sqlite3.connect(db_path("generator_eval"))
        try:
            return connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {table: executor.submit(count_rows, table) for table in tables}
        return {table: futures[table].result() for table in tables}
