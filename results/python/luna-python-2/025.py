import sqlite3
from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_count,
                COUNT(*) - COUNT(total) AS null_count,
                COUNT(DISTINCT total) AS distinct_count,
                MIN(total) AS min_value,
                MAX(total) AS max_value
            FROM purchase_orders
        """).fetchone()

    return {
        "count": row[0],
        "null-count": row[1],
        "distinct": row[2],
        "min": row[3],
        "max": row[4],
    }
