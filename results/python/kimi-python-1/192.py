import sqlite3

from runtime import HttpError, db_path


def _get_integer(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing required argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            pass
    raise HttpError(400, f"Argument '{name}' must be an integer")


def handle(args, request, response):
    limit = _get_integer(args, "limit")
    offset = _get_integer(args, "offset")

    if limit < 0:
        raise HttpError(400, "Argument 'limit' must be non-negative")
    if offset < 0:
        raise HttpError(400, "Argument 'offset' must be non-negative")

    connection = sqlite3.connect(db_path("chinook"))
    try:
        cursor = connection.execute(
            "SELECT AlbumId, Title FROM Album ORDER BY AlbumId ASC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = [{"AlbumId": album_id, "Title": title} for album_id, title in cursor.fetchall()]
    finally:
        connection.close()

    return rows
