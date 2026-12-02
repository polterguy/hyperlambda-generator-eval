from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    actor = args.get("actor")
    if not isinstance(actor, str):
        raise HttpError(400, "actor must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT COUNT(*) FROM audit_log WHERE actor = ?",
            (actor,),
        ).fetchone()

    return {"events": row[0]}
