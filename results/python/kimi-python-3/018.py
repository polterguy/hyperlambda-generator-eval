import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        tables = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND name <> 'products'"
            )
        ]

        records = []
        for table in tables:
            quoted = '"' + table.replace('"', '""') + '"'
            for fk in conn.execute(f"PRAGMA foreign_key_list({quoted})"):
                # columns: id, seq, table, from, to, on_update, on_delete, match
                if fk[2] == "products":
                    records.append({"table": table, "from": fk[3], "to": fk[4]})

        records.sort(key=lambda record: record["table"])
        return records
    finally:
        conn.close()
