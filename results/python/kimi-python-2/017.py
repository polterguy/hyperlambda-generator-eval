import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute("PRAGMA table_info(shipment_lines)").fetchall()
    finally:
        conn.close()

    if not rows:
        raise HttpError(404, "table 'shipment_lines' not found")

    # PRAGMA table_info columns: cid, name, type, notnull, dflt_value, pk
    # pk is the 1-based position within the primary key, or 0 for non-key columns.
    key_columns = [
        {"name": row[1], "pk": row[5]}
        for row in rows
        if row[5] > 0
    ]
    key_columns.sort(key=lambda col: col["pk"])

    log("info", "read primary key definition", table="shipment_lines", columns=len(key_columns))
    return key_columns
