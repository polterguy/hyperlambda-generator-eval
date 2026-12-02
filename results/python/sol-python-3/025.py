import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT COUNT(*) AS "count",
                   COUNT(*) - COUNT("total") AS "null-count",
                   COUNT(DISTINCT "total") AS "distinct",
                   MIN("total") AS "min",
                   MAX("total") AS "max"
            FROM "purchase_orders"
            """
        ).fetchone()
    return dict(row)
