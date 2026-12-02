from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            """
            SELECT COUNT(*), COUNT(*) - COUNT(total), COUNT(DISTINCT total),
                   MIN(total), MAX(total)
            FROM purchase_orders
            """
        ).fetchone()
        return {
            "count": row[0],
            "null-count": row[1],
            "distinct": row[2],
            "min": row[3],
            "max": row[4],
        }
    finally:
        conn.close()
