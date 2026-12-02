import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    try:
        conn = sqlite3.connect(db_path("generator_eval"))
        try:
            cur = conn.execute("SELECT COUNT(*) FROM suppliers")
            count = cur.fetchone()[0]
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise HttpError(500, f"Database error: {exc}")

    return {"n": count}
