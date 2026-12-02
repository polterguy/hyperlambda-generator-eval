from runtime import HttpError, db_path


def handle(args, request, response):
    values = {}
    for name in ("limit", "offset"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"{name} must be an integer")
        if value < 0:
            raise HttpError(400, f"{name} must be non-negative")
        values[name] = value

    with __import__("sqlite3").connect(db_path("chinook")) as connection:
        rows = connection.execute(
            """
            SELECT AlbumId, Title
            FROM Album
            ORDER BY AlbumId ASC
            LIMIT ? OFFSET ?
            """,
            (values["limit"], values["offset"]),
        ).fetchall()

    return [{"AlbumId": album_id, "Title": title} for album_id, title in rows]
