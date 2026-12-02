import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            """
            SELECT status AS status, COUNT(*) AS how_many
            FROM purchase_orders
            GROUP BY status
            ORDER BY how_many DESC, status ASC
            """
        ).fetchall()
    finally:
        conn.close()

    return [{"status": status, "how_many": how_many} for status, how_many in rows]
