import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def _require_int(args, name):
    if name not in args:
        raise HttpError(400, 'missing mandatory argument "%s"' % name)
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, 'argument "%s" must be an int' % name)
    return value


def handle(args, request, response):
    student = _require_int(args, "student")
    from_course = _require_int(args, "from")
    to_course = _require_int(args, "to")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # The `with conn` block commits on success and rolls back on any
        # error, so a failing INSERT also undoes the DELETE.
        with conn:
            conn.execute(
                "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                (from_course, student),
            )
            conn.execute(
                "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                (to_course, student),
            )
    except sqlite3.Error as exc:
        raise HttpError(500, "could not move student: %s" % exc)
    finally:
        conn.close()

    return {"moved": True}
