import sqlite3

from runtime import HttpError, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            'SELECT "supplier_id", "name", "country", "rating" '
            'FROM "suppliers" ORDER BY "supplier_id" ASC'
        )
        return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as exc:
        log("error", "Failed to read suppliers table", error=str(exc))
        raise HttpError(500, f"Database error: {exc}")
    finally:
        conn.close()
