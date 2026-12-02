from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()

        result = []
        for (table_name,) in tables:
            if table_name.casefold() == "products":
                continue

            escaped_name = table_name.replace('"', '""')
            foreign_keys = conn.execute(
                f'PRAGMA foreign_key_list("{escaped_name}")'
            ).fetchall()

            for fk in foreign_keys:
                referenced_table = fk[2]
                if referenced_table.casefold() == "products":
                    result.append({
                        "table": table_name,
                        "from": fk[3],
                        "to": fk[4],
                    })

        return result
    finally:
        conn.close()
