import sqlite3

from runtime import HttpError, db_path


def _paging_value(args, name, default):
    if name not in args:
        return default
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise HttpError(400, f"{name} must be a non-negative integer")
    return value


def handle(args, request, response):
    limit = _paging_value(args, "limit", 25)
    offset = _paging_value(args, "offset", 0)

    with sqlite3.connect(db_path("generator_eval")) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT po_id, total
            FROM purchase_orders
            ORDER BY po_id ASC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    return [dict(row) for row in rows]
