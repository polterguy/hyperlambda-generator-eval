import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        conn = sqlite3.connect(db_path("generator_eval"))
    except Exception as exc:
        log("error", "failed to connect to database", error=str(exc))
        raise HttpError(500, "Could not connect to the database")

    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            'SELECT supplier_id, name, country, rating FROM suppliers ORDER BY supplier_id ASC'
        )
        rows = [
            {
                "supplier_id": row["supplier_id"],
                "name": row["name"],
                "country": row["country"],
                "rating": row["rating"],
            }
            for row in cursor.fetchall()
        ]
    except sqlite3.Error as exc:
        log("error", "failed to read suppliers table", error=str(exc))
        raise HttpError(500, "Could not read the suppliers table")
    finally:
        conn.close()

    return rows
