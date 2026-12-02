import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    def required_int(name):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"{name} must be an integer")
        return value

    student = required_int("student")
    source_course = required_int("from")
    target_course = required_int("to")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        connection.execute("BEGIN")
        cursor = connection.execute(
            "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
            (source_course, student),
        )
        if cursor.rowcount == 0:
            raise HttpError(404, "Enrollment not found")

        connection.execute(
            "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
            (target_course, student),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    return {"moved": True}
