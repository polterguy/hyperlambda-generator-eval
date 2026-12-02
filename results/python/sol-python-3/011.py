import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT country, COUNT(*) AS count
            FROM suppliers
            GROUP BY country
            ORDER BY count DESC, country ASC
            """
        ).fetchall()

    return [{"country": country, "count": count} for country, count in rows]
