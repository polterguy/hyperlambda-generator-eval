import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        (mean,) = connection.execute("SELECT AVG(rating) FROM suppliers").fetchone()
    return {"mean": mean}
