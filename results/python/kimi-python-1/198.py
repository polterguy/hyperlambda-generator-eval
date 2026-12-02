import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: name")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute("INSERT INTO Genre (Name) VALUES (?)", (name,))
        conn.commit()
        genre_id = cursor.lastrowid
    finally:
        conn.close()

    return {"id": genre_id}
