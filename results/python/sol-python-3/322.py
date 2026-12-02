import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("student", "from", "to"):
        value = args.get(name)
        if type(value) is not int or not -(2**63) <= value < 2**63:
            raise HttpError(400, f"{name} must be a 64-bit integer")

    student = args["student"]
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            with conn:
                conn.execute("BEGIN")
                conn.execute(
                    "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                    (args["from"], student),
                )
                conn.execute(
                    "INSERT OR ABORT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                    (args["to"], student),
                )
        except sqlite3.IntegrityError as exc:
            raise HttpError(409, "The enrollment could not be moved") from exc

    return {"moved": True}
