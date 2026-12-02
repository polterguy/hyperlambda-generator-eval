import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    student = args.get("student")
    from_course = args.get("from")
    to_course = args.get("to")

    for name, value in (("student", student), ("from", from_course), ("to", to_course)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise HttpError(400, f'argument "{name}" is mandatory and must be an int')

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            conn.execute(
                "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                (from_course, student),
            )
            conn.execute(
                "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                (to_course, student),
            )
    except sqlite3.IntegrityError as exc:
        raise HttpError(409, f"could not move student: {exc}") from exc
    finally:
        conn.close()

    return {"moved": True}
