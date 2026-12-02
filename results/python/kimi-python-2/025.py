import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            """
            SELECT
                COUNT(*) AS cnt,
                COALESCE(SUM(CASE WHEN total IS NULL THEN 1 ELSE 0 END), 0) AS null_cnt,
                COUNT(DISTINCT total) AS distinct_cnt,
                MIN(total) AS min_val,
                MAX(total) AS max_val
            FROM purchase_orders
            """
        )
        row = cur.fetchone()
    finally:
        conn.close()

    return {
        "count": row[0],
        "null-count": row[1],
        "distinct": row[2],
        "min": row[3],
        "max": row[4],
    }
