import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        return [
            {"name": name, "pk": pk}
            for name, pk in conn.execute(
                """
                SELECT name, pk
                FROM pragma_table_info('shipment_lines')
                WHERE pk > 0
                ORDER BY pk
                """
            )
        ]
