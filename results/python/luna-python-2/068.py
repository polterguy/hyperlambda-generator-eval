from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT name FROM suppliers WHERE supplier_id = ?", (4,)
        ).fetchone()

    if row is None:
        raise HttpError(404, "Supplier not found")

    return {"shout": row[0].upper()}
