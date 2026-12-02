from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    after_id = args.get("afterId")

    if "afterId" in args:
        if isinstance(after_id, bool) or not isinstance(after_id, int):
            raise HttpError(400, "afterId must be an integer")
        if not -(2**63) <= after_id <= 2**63 - 1:
            raise HttpError(400, "afterId is out of range")

    connection = sqlite3.connect(db_path("generator_eval"))
    connection.row_factory = sqlite3.Row
    try:
        if "afterId" in args:
            rows = connection.execute(
                "SELECT po_id, total FROM purchase_orders "
                "WHERE po_id > ? ORDER BY po_id ASC LIMIT 10",
                (after_id,),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT po_id, total FROM purchase_orders "
                "ORDER BY po_id ASC LIMIT 10"
            ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
