import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            """
            SELECT country, COUNT(*) AS count
            FROM suppliers
            GROUP BY country
            ORDER BY count DESC, country ASC
            """
        )
        return [
            {"country": country, "count": count}
            for country, count in cursor.fetchall()
        ]
    finally:
        conn.close()
