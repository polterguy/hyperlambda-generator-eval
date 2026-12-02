import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
        tables = [row[0] for row in cur.fetchall()]

        records = []
        for table in tables:
            if table == "products":
                continue
            safe_name = table.replace('"', '""')
            cur.execute(f'PRAGMA foreign_key_list("{safe_name}")')
            for fk in cur.fetchall():
                # columns: id, seq, table, from, to, on_update, on_delete, match
                if fk[2] == "products":
                    records.append({
                        "table": table,
                        "from": fk[3],
                        "to": fk[4],
                    })

        records.sort(key=lambda r: r["table"])
        return records
    finally:
        conn.close()
