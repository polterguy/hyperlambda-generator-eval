import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    try:
        conn = sqlite3.connect(db_path("generator_eval"))
    except Exception:
        raise HttpError(500, "Could not connect to the database")

    try:
        cursor = conn.execute(
            'SELECT "supplier_id", "name" FROM "suppliers" '
            'WHERE "country" = ? ORDER BY "supplier_id" ASC',
            ("France",),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"supplier_id": row[0], "name": row[1]} for row in rows]
