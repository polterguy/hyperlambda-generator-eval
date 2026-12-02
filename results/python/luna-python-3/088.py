from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    query = "SELECT po_id, total FROM purchase_orders"
    params = ()

    if "afterId" in args:
        after_id = args["afterId"]
        if (
            isinstance(after_id, bool)
            or not isinstance(after_id, int)
            or not -(2**63) <= after_id <= 2**63 - 1
        ):
            raise HttpError(400, "afterId must be a 64-bit integer")
        query += " WHERE po_id > ?"
        params = (after_id,)

    query += " ORDER BY po_id ASC LIMIT 10"

    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(query, params).fetchall()

    return [{"po_id": row[0], "total": row[1]} for row in rows]
