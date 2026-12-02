import sqlite3

from runtime import HttpError, db_path, log

DEFAULT_LIMIT = 25


def _parse_long(name, value):
    """Convert a JSON argument value to an integer, raising a 4xx on invalid input."""
    if isinstance(value, bool):  # bool is a subclass of int; reject it explicitly
        raise HttpError(400, f"Argument '{name}' must be a long integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, f"Argument '{name}' must be a long integer")
    raise HttpError(400, f"Argument '{name}' must be a long integer")


def handle(args, request, response):
    limit = args.get("limit")
    offset = args.get("offset")

    if limit is not None:
        limit = _parse_long("limit", limit)
        if limit < 0:
            raise HttpError(400, "Argument 'limit' must not be negative")
    else:
        limit = DEFAULT_LIMIT

    if offset is not None:
        offset = _parse_long("offset", offset)
        if offset < 0:
            raise HttpError(400, "Argument 'offset' must not be negative")
    else:
        offset = 0

    log("debug", "reading purchase_orders", limit=limit, offset=offset)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT po_id, total FROM purchase_orders "
            "ORDER BY po_id ASC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = [{"po_id": po_id, "total": total} for po_id, total in cursor.fetchall()]
    finally:
        conn.close()

    return rows
