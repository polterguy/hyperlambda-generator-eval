import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            'SELECT country, COUNT(*) AS count '
            'FROM suppliers '
            'GROUP BY country '
            'ORDER BY count DESC, country ASC'
        ).fetchall()
    finally:
        conn.close()

    return [{"country": country, "count": count} for country, count in rows]
