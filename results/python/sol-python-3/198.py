import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "name is required and must be a string")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        with connection:
            cursor = connection.execute(
                'INSERT INTO "Genre" ("Name") VALUES (?)',
                (name,),
            )
            genre_id = cursor.lastrowid

    return {"id": genre_id}
