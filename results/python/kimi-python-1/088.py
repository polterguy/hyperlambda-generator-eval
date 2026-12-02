import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    after_id = args.get("afterId")

    if after_id is not None:
        if isinstance(after_id, bool):
            raise HttpError(400, "afterId must be an integer")
        if isinstance(after_id, int):
            pass
        elif isinstance(after_id, float) and after_id.is_integer():
            after_id = int(after_id)
        elif isinstance(after_id, str):
            try:
                after_id = int(after_id.strip())
            except ValueError:
                raise HttpError(400, "afterId must be an integer")
        else:
            raise HttpError(400, "afterId must be an integer")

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
                "WHERE po_id > ? ORDER BY po_id ASC LIMIT 10",
                (after_id,),
            ).fetchall()
    finally:
        conn.close()

    return [{"po_id": row[0], "total": row[1]} for row in rows]
