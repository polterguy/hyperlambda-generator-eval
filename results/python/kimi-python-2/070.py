import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    actor = args.get("actor")
    if actor is None:
        raise HttpError(400, "missing required argument: actor")
    if not isinstance(actor, str):
        raise HttpError(400, "argument 'actor' must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT COUNT(*) FROM audit_log WHERE actor = ?",
            (actor,),
        )
        count = cur.fetchone()[0]
    finally:
        conn.close()

    return {"events": count}
