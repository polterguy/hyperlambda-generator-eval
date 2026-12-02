import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        tables = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%'"
            )
        ]

        result = []
        for table in tables:
            if table == "products":
                continue
            quoted = '"' + table.replace('"', '""') + '"'
            for fk in conn.execute(f"PRAGMA foreign_key_list({quoted})"):
                # fk: (id, seq, table, from, to, on_update, on_delete, match)
                if fk[2] == "products":
                    result.append({"table": table, "from": fk[3], "to": fk[4]})

        result.sort(key=lambda r: (r["table"], r["from"]))
        return result
    finally:
        conn.close()
