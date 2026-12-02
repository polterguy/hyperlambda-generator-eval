import sqlite3
from contextlib import closing

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    records = []
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        tables = conn.execute(
            """
            SELECT name
            FROM main.sqlite_schema
            WHERE type = 'table' AND name <> 'products' COLLATE NOCASE
            ORDER BY name
            """
        ).fetchall()
        primary_key = dict(conn.execute(
            "SELECT pk, name FROM pragma_table_info('products', 'main') WHERE pk > 0"
        ))

        for (table,) in tables:
            foreign_keys = conn.execute(
                """
                SELECT seq, "from", "to"
                FROM pragma_foreign_key_list(?, 'main')
                WHERE "table" = 'products' COLLATE NOCASE
                ORDER BY id, seq
                """,
                (table,),
            )
            for seq, source, target in foreign_keys:
                records.append({
                    "table": table,
                    "from": source,
                    "to": target if target is not None else primary_key.get(seq + 1),
                })

    return records
