import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            """
            SELECT
                COUNT(*) AS "count",
                SUM(CASE WHEN "total" IS NULL THEN 1 ELSE 0 END) AS "null-count",
                COUNT(DISTINCT "total") AS "distinct",
                MIN("total") AS "min",
                MAX("total") AS "max"
            FROM "purchase_orders"
            """
        )
        row = cur.fetchone()
    except sqlite3.Error as exc:
        log("error", "failed to profile purchase_orders.total", error=str(exc))
        raise HttpError(500, "failed to profile the purchase_orders table")
    finally:
        conn.close()

    return {
        "count": row[0],
        "null-count": row[1],
        "distinct": row[2],
        "min": row[3],
        "max": row[4],
    }
