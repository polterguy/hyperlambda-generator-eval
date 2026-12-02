import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT supplier_id, name, country, rating "
                "FROM suppliers ORDER BY supplier_id ASC"
            ).fetchall()
            return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise HttpError(500, "Unable to read suppliers") from exc
