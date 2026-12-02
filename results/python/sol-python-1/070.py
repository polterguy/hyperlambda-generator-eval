import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    actor = args.get("actor")
    if not isinstance(actor, str):
        raise HttpError(400, "actor must be a string")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        count, = connection.execute(
            "SELECT COUNT(*) FROM audit_log WHERE actor = ?", (actor,)
        ).fetchone()

    return {"events": count}
