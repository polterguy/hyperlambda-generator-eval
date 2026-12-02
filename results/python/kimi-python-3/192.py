import sqlite3

from runtime import HttpError, db_path


def _to_int(value, name):
    if isinstance(value, bool):
        raise HttpError(400, f'"{name}" must be an integer')
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            raise HttpError(400, f'"{name}" must be an integer')
    raise HttpError(400, f'"{name}" must be an integer')


def handle(args, request, response):
    if "limit" not in args:
        raise HttpError(400, 'missing mandatory argument "limit"')
    if "offset" not in args:
        raise HttpError(400, 'missing mandatory argument "offset"')

    limit = _to_int(args["limit"], "limit")
    offset = _to_int(args["offset"], "offset")

    if limit < 0:
        raise HttpError(400, '"limit" must be non-negative')
    if offset < 0:
        raise HttpError(400, '"offset" must be non-negative')

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            "SELECT AlbumId, Title FROM Album ORDER BY AlbumId ASC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"AlbumId": album_id, "Title": title} for album_id, title in rows]
