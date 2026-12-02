import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    params = ()
    query = "SELECT po_id, total FROM purchase_orders"

    if "afterId" in args:
        after_id = args["afterId"]
        if type(after_id) is not int or not -(2**63) <= after_id < 2**63:
            raise HttpError(400, "afterId must be a signed 64-bit integer.")
        query += " WHERE po_id > ?"
        params = (after_id,)

    query += " ORDER BY po_id ASC LIMIT 10"

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(query, params)]
