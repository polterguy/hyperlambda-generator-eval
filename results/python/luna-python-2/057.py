import sqlite3
from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        mean = conn.execute("SELECT AVG(rating) FROM suppliers").fetchone()[0]
    return {"mean": mean}
