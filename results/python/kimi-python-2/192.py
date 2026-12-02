import sqlite3

from runtime import HttpError, db_path


def _require_int(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Argument {name} must be an integer")
    if value < 0:
        raise HttpError(400, f"Argument {name} must be non-negative")
    return value


def handle(args, request, response):
    limit = _require_int(args, "limit")
    offset = _require_int(args, "offset")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT "AlbumId", "Title" FROM "Album" '
            'ORDER BY "AlbumId" ASC LIMIT ? OFFSET ?',
            (limit, offset),
        )
        rows = [
            {"AlbumId": album_id, "Title": title}
            for album_id, title in cursor.fetchall()
        ]
    finally:
        conn.close()

    return rows
