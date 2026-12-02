import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    after_id = args.get("afterId")

    if "afterId" in args:
        if isinstance(after_id, bool) or not isinstance(after_id, int):
            raise HttpError(400, "afterId must be an integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        if "afterId" in args:
            rows = conn.execute(
                """
                SELECT po_id, total
                FROM purchase_orders
                WHERE po_id > ?
                ORDER BY po_id ASC
                LIMIT 10
                """,
                (after_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT po_id, total
                FROM purchase_orders
                ORDER BY po_id ASC
                LIMIT 10
                """
            ).fetchall()

    return [{"po_id": row["po_id"], "total": row["total"]} for row in rows]
