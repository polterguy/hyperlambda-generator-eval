import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "Argument 'name' is required and must be a string.")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cur = conn.execute("INSERT INTO Genre (Name) VALUES (?)", (name,))
        conn.commit()
        genre_id = cur.lastrowid
    finally:
        conn.close()

    return {"id": genre_id}
