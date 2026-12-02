import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            'SELECT SUM("total") FROM "purchase_orders" WHERE "status" = ?',
            ("received",),
        )
        revenue = cur.fetchone()[0]
    except sqlite3.Error as exc:
        log("error", "database query failed", error=str(exc))
        raise HttpError(500, "database query failed")
    finally:
        conn.close()

    if revenue is None:
        revenue = 0

    return {"revenue": revenue}
