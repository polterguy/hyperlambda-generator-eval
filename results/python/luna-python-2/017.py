from runtime import db_path


def handle(args, request, response):
    import sqlite3

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute('PRAGMA table_info("shipment_lines")').fetchall()
        return [
            {"name": row[1], "pk": row[5]}
            for row in sorted((row for row in rows if row[5] > 0), key=lambda row: row[5])
        ]
    finally:
        conn.close()
