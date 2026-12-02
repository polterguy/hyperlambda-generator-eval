import sqlite3

from runtime import db_path


def handle(args, request, response):
    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute(
            'SELECT SUM("total") FROM "purchase_orders" WHERE "status" = ?',
            ("received",),
        )
        row = cursor.fetchone()
    finally:
        connection.close()

    return {"revenue": row[0] if row and row[0] is not None else 0}
