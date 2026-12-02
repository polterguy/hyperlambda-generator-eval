from runtime import HttpError, db_path


def _paging_arg(args, name):
    if name not in args:
        return None

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"{name} must be an integer")
    if value < 0:
        raise HttpError(400, f"{name} must be non-negative")
    return value


def handle(args, request, response):
    limit = _paging_arg(args, "limit")
    offset = _paging_arg(args, "offset")

    if limit is None:
        limit = 25

    query = "SELECT po_id, total FROM purchase_orders ORDER BY po_id ASC LIMIT ?"
    parameters = [limit]
    if offset is not None:
        query += " OFFSET ?"
        parameters.append(offset)

    connection = __import__("sqlite3").connect(db_path("generator_eval"))
    try:
        rows = connection.execute(query, parameters).fetchall()
        return [{"po_id": row[0], "total": row[1]} for row in rows]
    finally:
        connection.close()
