import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            'SELECT supplier_id, name FROM suppliers WHERE country = ? ORDER BY supplier_id ASC',
            ("France",),
        )
        return [
            {"supplier_id": row[0], "name": row[1]}
            for row in cursor.fetchall()
        ]
    except sqlite3.Error as exc:
        raise HttpError(400, f"Database error: {exc}")
    finally:
        conn.close()
