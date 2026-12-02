import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        n = conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0]
    return {"n": n}
