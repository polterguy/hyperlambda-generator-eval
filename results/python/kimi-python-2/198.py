import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "missing or invalid argument: name")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute("INSERT INTO Genre (Name) VALUES (?)", (name,))
        conn.commit()
        return {"id": cursor.lastrowid}
    finally:
        conn.close()
