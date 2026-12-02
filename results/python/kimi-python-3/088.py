import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    after_id = args.get("afterId")

    if after_id is not None:
        # "afterId" is a long argument: reject booleans and non-integers.
        if isinstance(after_id, bool) or not isinstance(after_id, int):
            raise HttpError(400, "afterId must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.cursor()
        if after_id is not None:
            cursor.execute(
                "SELECT po_id, total FROM purchase_orders "
                "WHERE po_id > ? ORDER BY po_id ASC LIMIT 10",
                (after_id,),
            )
        else:
            cursor.execute(
                "SELECT po_id, total FROM purchase_orders "
                "ORDER BY po_id ASC LIMIT 10"
            )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"po_id": row[0], "total": row[1]} for row in rows]
