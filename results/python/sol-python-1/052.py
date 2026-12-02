import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        revenue = connection.execute(
            "SELECT COALESCE(SUM(total), 0) FROM purchase_orders WHERE status = ?",
            ("received",),
        ).fetchone()[0]
    return {"revenue": revenue}
