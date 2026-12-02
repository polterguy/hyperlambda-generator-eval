import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT s.name AS "table",
                   fk."from" AS "from",
                   COALESCE(fk."to", pk.name) AS "to"
            FROM main.sqlite_schema AS s
            CROSS JOIN pragma_foreign_key_list(s.name, 'main') AS fk
            LEFT JOIN pragma_table_info('products', 'main') AS pk
                ON fk."to" IS NULL AND pk.pk = fk.seq + 1
            WHERE s.type = 'table'
              AND s.name COLLATE NOCASE <> 'products'
              AND fk."table" COLLATE NOCASE = 'products'
            ORDER BY s.name, fk.id, fk.seq
            """
        )
        return [dict(row) for row in rows]
