import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def require_int(args, name):
    value = args.get(name)
    if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
        raise HttpError(400, f"'{name}' must be a signed 64-bit integer.")
    return value


def handle(args, request, response):
    student = require_int(args, "student")
    source = require_int(args, "from")
    destination = require_int(args, "to")

    try:
        with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
            with conn:
                conn.execute("BEGIN")
                conn.execute(
                    "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                    (source, student),
                )
                conn.execute(
                    "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                    (destination, student),
                )
    except sqlite3.IntegrityError:
        raise HttpError(409, "The enrollment move violates a database constraint.") from None

    return {"moved": True}
