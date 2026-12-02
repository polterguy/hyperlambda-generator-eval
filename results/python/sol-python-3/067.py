import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    album_id = args.get("albumId")
    if type(album_id) is not int or not -(2**63) <= album_id < 2**63:
        raise HttpError(400, "albumId must be a signed 64-bit integer.")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        count = connection.execute(
            'SELECT COUNT(*) FROM "Track" WHERE "AlbumId" = ?',
            (album_id,),
        ).fetchone()[0]

    return {"tracks": count}
