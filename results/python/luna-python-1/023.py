from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    def paging_value(name):
        if name not in args:
            return None
        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"{name} must be a non-negative integer")
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            raise HttpError(400, f"{name} must be a non-negative integer")
        if parsed < 0 or str(parsed) != str(value).strip():
            raise HttpError(400, f"{name} must be a non-negative integer")
        return parsed

    limit = paging_value("limit")
    offset = paging_value("offset")

    sql = "SELECT po_id, total FROM purchase_orders ORDER BY po_id ASC LIMIT ?"
    parameters = [25 if limit is None else limit]
    if offset is not None:
        sql += " OFFSET ?"
        parameters.append(offset)

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, parameters).fetchall()
        return [dict(row) for row in rows]
