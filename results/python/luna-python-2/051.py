from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            """
            SELECT status, COUNT(*) AS how_many
            FROM purchase_orders
            GROUP BY status
            ORDER BY how_many DESC, status ASC
            """
        ).fetchall()

    return [{"status": status, "how_many": how_many} for status, how_many in rows]
