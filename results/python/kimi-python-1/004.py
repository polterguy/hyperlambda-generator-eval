import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "argument 'name' is required and must be a string")

    country = args.get("country")
    if not isinstance(country, str) or not country:
        raise HttpError(400, "argument 'country' is required and must be a string")

    rating = args.get("rating")
    if isinstance(rating, bool) or not isinstance(rating, (int, float)):
        raise HttpError(400, "argument 'rating' is required and must be a number")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO suppliers (name, country, rating) VALUES (?, ?, ?)",
            (name, country, float(rating)),
        )
        conn.commit()
        supplier_id = cur.lastrowid
    finally:
        conn.close()

    return {"supplier_id": supplier_id}
