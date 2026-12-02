from runtime import db_path

def handle(args, request, response):
    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            'SELECT COALESCE(SUM("total"), 0) FROM "purchase_orders" WHERE "status" = ?',
            ("received",),
        ).fetchone()

    return {"revenue": row[0]}
