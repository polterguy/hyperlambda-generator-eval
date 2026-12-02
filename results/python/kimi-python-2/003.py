import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    pattern = args.get("pattern")
    if not isinstance(pattern, str):
        raise HttpError(400, "Missing or invalid required argument: pattern")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT product_id, title FROM products "
            "WHERE title LIKE ? ORDER BY product_id ASC",
            (pattern,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"product_id": row[0], "title": row[1]} for row in rows]
