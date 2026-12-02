import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT supplier_id, name
            FROM suppliers
            WHERE country = ?
            ORDER BY supplier_id ASC
            """,
            ("France",),
        )
        return [
            {"supplier_id": supplier_id, "name": name}
            for supplier_id, name in rows
        ]
