from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            """
            SELECT country, COUNT(*) AS count
            FROM suppliers
            GROUP BY country
            ORDER BY count DESC, country ASC
            """
        ).fetchall()

    return [{"country": country, "count": count} for country, count in rows]
