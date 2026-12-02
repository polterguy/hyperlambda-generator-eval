import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            'SELECT SUM("total") FROM "purchase_orders" WHERE "status" = ?',
            ("received",),
        )
        revenue = cur.fetchone()[0]
    finally:
        conn.close()

    return {"revenue": revenue}
