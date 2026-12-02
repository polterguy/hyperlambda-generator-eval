import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    after_id = args.get("afterId")

    if after_id is not None:
        if isinstance(after_id, bool) or not isinstance(after_id, int):
            raise HttpError(400, "afterId must be a long integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        if after_id is None:
            rows = conn.execute(
                "SELECT po_id, total FROM purchase_orders "
                "ORDER BY po_id ASC LIMIT 10"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT po_id, total FROM purchase_orders "
                "WHERE po_id > ? "
                "ORDER BY po_id ASC LIMIT 10",
                (after_id,),
            ).fetchall()
    finally:
        conn.close()

    return [{"po_id": po_id, "total": total} for po_id, total in rows]
