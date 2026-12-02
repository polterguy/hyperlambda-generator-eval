import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    values = {}
    for name in ("student", "from", "to"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"'{name}' must be an integer")
        values[name] = value

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            conn.execute(
                "DELETE FROM enrollment WHERE course_id = ? AND student_id = ?",
                (values["from"], values["student"]),
            )
            conn.execute(
                "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)",
                (values["to"], values["student"]),
            )
    finally:
        conn.close()

    return {"moved": True}
