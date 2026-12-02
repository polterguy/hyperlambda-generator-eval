import sqlite3
from runtime import HttpError, db_path


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            n = conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0]
        return {"n": n}
    except sqlite3.Error:
        raise HttpError(500, "Could not read suppliers")
