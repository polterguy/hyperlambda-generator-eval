import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

from runtime import db_path


_QUERIES = {
    "suppliers": "SELECT COUNT(*) FROM suppliers",
    "products": "SELECT COUNT(*) FROM products",
    "purchase_orders": "SELECT COUNT(*) FROM purchase_orders",
}


def _count(database, query):
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(query).fetchone()[0]


def handle(args, request, response):
    database = db_path("generator_eval")
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            table: executor.submit(_count, database, query)
            for table, query in _QUERIES.items()
        }
        return {table: future.result() for table, future in futures.items()}
