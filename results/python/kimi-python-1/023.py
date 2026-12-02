import sqlite3

from runtime import HttpError, db_path


def _as_long(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f'argument "{name}" must be a long integer')
    if value < 0:
        raise HttpError(400, f'argument "{name}" must not be negative')
    return value


def handle(args, request, response):
    limit = 25
    if "limit" in args:
        limit = _as_long(args["limit"], "limit")

    offset = 0
    if "offset" in args:
        offset = _as_long(args["offset"], "offset")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT po_id, total FROM purchase_orders "
            "ORDER BY po_id ASC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        return [
            {"po_id": po_id, "total": total}
            for po_id, total in cursor.fetchall()
        ]
    finally:
        conn.close()
