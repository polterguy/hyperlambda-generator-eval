import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    with sqlite3.connect(db_path("chinook")) as conn:
        cursor = conn.execute(
            "INSERT INTO Genre (Name) VALUES (?)",
            (name,),
        )
        genre_id = cursor.lastrowid

    return {"id": genre_id}
