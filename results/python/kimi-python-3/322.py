import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def _require_int(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: '{name}'")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    return value


def handle(args, request, response):
    student = _require_int(args, "student")
    from_course = _require_int(args, "from")
    to_course = _require_int(args, "to")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        try:
            with conn:  # single transaction: commits on success, rolls back on error
                conn.execute(
                    "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                    (from_course, student),
                )
                conn.execute(
                    "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                    (to_course, student),
                )
        except sqlite3.Error as exc:
            # The transaction was rolled back, leaving the table unchanged.
            raise HttpError(409, f"Could not move student {student} to course {to_course}: {exc}")

    return {"moved": True}
