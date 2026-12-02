import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    actor = args.get("actor")
    if not isinstance(actor, str):
        raise HttpError(400, "actor must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM audit_log WHERE actor = ?",
            (actor,),
        ).fetchone()
        return {"events": row[0]}
    finally:
        conn.close()
