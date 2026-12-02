import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    if "afterId" in args:
        after_id = args["afterId"]
        if type(after_id) is not int or not -(2**63) <= after_id < 2**63:
            raise HttpError(400, "afterId must be a signed 64-bit integer.")
        query = """
            SELECT po_id, total
            FROM purchase_orders
            WHERE po_id > ?
            ORDER BY po_id ASC
            LIMIT 10
        """
        params = (after_id,)
    else:
        query = """
            SELECT po_id, total
            FROM purchase_orders
            ORDER BY po_id ASC
            LIMIT 10
        """
        params = ()

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        return [
            {"po_id": po_id, "total": total}
            for po_id, total in conn.execute(query, params)
        ]
