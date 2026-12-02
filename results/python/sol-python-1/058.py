import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM purchase_orders WHERE status = ?", ("cancelled",)
            )
            rows_changed = cursor.rowcount
    return {"rows_changed": rows_changed}
