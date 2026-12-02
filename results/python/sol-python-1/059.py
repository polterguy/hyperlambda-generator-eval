import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        latest = connection.execute(
            'SELECT MAX("placed") FROM "purchase_orders"'
        ).fetchone()[0]
    return {"latest": latest}
