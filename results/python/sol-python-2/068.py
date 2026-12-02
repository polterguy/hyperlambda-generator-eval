import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        row = connection.execute(
            "SELECT name FROM suppliers WHERE supplier_id = ?", (4,)
        ).fetchone()

    if row is None:
        raise HttpError(404, "Supplier not found")

    return {"shout": row[0].upper()}
