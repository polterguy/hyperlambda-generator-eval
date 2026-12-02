import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            'SELECT "supplier_id", "name", "country", "rating" '
            'FROM "suppliers" ORDER BY "supplier_id" ASC'
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {
            "supplier_id": row[0],
            "name": row[1],
            "country": row[2],
            "rating": row[3],
        }
        for row in rows
    ]
