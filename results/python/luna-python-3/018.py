from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()

        results = []
        for (table_name,) in tables:
            quoted_name = '"' + table_name.replace('"', '""') + '"'
            foreign_keys = conn.execute(
                f"PRAGMA foreign_key_list({quoted_name})"
            ).fetchall()

            for fk in foreign_keys:
                _, sequence, referenced_table, from_column, to_column, *_ = fk
                if referenced_table is None or referenced_table.casefold() != "products":
                    continue

                if to_column is None:
                    primary_key_columns = conn.execute(
                        'PRAGMA table_info("products")'
                    ).fetchall()
                    primary_key_columns = sorted(
                        (row for row in primary_key_columns if row[5]),
                        key=lambda row: row[5],
                    )
                    if sequence < len(primary_key_columns):
                        to_column = primary_key_columns[sequence][1]

                results.append(
                    {
                        "table": table_name,
                        "from": from_column,
                        "to": to_column,
                    }
                )

        results.sort(key=lambda item: (item["table"].casefold(), item["table"]))
        return results
    finally:
        conn.close()
