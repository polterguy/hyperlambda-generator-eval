import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        rows = conn.execute(
            """
            SELECT status, COUNT(*) AS how_many
            FROM purchase_orders
            GROUP BY status
            ORDER BY how_many DESC, status ASC
            """
        )
        return [
            {"status": status, "how_many": how_many}
            for status, how_many in rows
        ]
