import sqlite3

from runtime import HttpError, db_path


def _parse_album_id(value):
    """Coerce the albumId argument to an int, raising 400 on invalid input."""
    if value is None:
        raise HttpError(400, "Missing mandatory argument: albumId")
    if isinstance(value, bool):
        raise HttpError(400, "albumId must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not value.is_integer():
            raise HttpError(400, "albumId must be an integer")
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if text:
            try:
                return int(text, 10)
            except ValueError:
                pass
        raise HttpError(400, "albumId must be an integer")
    raise HttpError(400, "albumId must be an integer")


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Request body must be a JSON object")

    album_id = _parse_album_id(args.get("albumId"))

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM Track WHERE AlbumId = ?",
            (album_id,),
        )
        tracks = cursor.fetchone()[0]
    finally:
        conn.close()

    return {"tracks": tracks}
