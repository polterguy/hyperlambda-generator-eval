import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def _paging_value(args, name, default):
    value = args.get(name, default)
    if type(value) is not int or not 0 <= value <= (1 << 63) - 1:
        raise HttpError(400, f"{name} must be a non-negative 64-bit integer")
    return value


def handle(args, request, response):
    limit = _paging_value(args, "limit", 25)
    offset = _paging_value(args, "offset", 0)

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT po_id, total
            FROM purchase_orders
            ORDER BY po_id ASC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        )
        return [dict(row) for row in rows]
