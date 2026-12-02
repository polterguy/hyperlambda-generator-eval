import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            """
            SELECT status, COUNT(*) AS how_many
            FROM purchase_orders
            GROUP BY status
            ORDER BY how_many DESC, status ASC
            """
        )
        result = [
            {"status": row[0], "how_many": row[1]}
            for row in cursor.fetchall()
        ]
    finally:
        conn.close()
    return result
