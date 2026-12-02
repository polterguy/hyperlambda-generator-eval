import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        row = connection.execute(
            """
            SELECT COUNT(*),
                   COUNT(*) - COUNT("total"),
                   COUNT(DISTINCT "total"),
                   MIN("total"),
                   MAX("total")
            FROM "purchase_orders"
            """
        ).fetchone()

    return dict(zip(("count", "null-count", "distinct", "min", "max"), row))
