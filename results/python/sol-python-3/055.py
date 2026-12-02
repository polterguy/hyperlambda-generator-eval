import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        n = conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0]
    return {"n": n}
