from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            'SELECT COUNT(*), '
            'SUM(CASE WHEN "total" IS NULL THEN 1 ELSE 0 END), '
            'COUNT(DISTINCT "total"), MIN("total"), MAX("total") '
            'FROM "purchase_orders"'
        ).fetchone()

    return {
        "count": row[0],
        "null-count": row[1],
        "distinct": row[2],
        "min": row[3],
        "max": row[4],
    }
