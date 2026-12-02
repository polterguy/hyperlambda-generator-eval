import sqlite3

from runtime import HttpError, db_path

DEFAULT_LIMIT = 25


def _parse_long(name, value):
    if isinstance(value, bool):
        raise HttpError(400, 'argument "{}" must be an integer'.format(name))
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, 'argument "{}" must be an integer'.format(name))
    raise HttpError(400, 'argument "{}" must be an integer'.format(name))


def handle(args, request, response):
    limit = DEFAULT_LIMIT
    offset = 0

    if "limit" in args:
        limit = _parse_long("limit", args["limit"])
        if limit < 0:
            raise HttpError(400, 'argument "limit" must not be negative')

    if "offset" in args:
        offset = _parse_long("offset", args["offset"])
        if offset < 0:
            raise HttpError(400, 'argument "offset" must not be negative')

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
