import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def paging_value(args, name, default):
    value = args.get(name, default)
    if type(value) is not int or not 0 <= value <= 2**63 - 1:
        raise HttpError(400, f"{name} must be a non-negative 64-bit integer")
    return value


def handle(args, request, response):
    limit = paging_value(args, "limit", 25)
    offset = paging_value(args, "offset", 0)

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT po_id, total
            FROM purchase_orders
            ORDER BY po_id ASC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        )
        return [{"po_id": po_id, "total": total} for po_id, total in rows]
