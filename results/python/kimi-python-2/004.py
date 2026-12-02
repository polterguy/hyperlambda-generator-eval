import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if name is None:
        raise HttpError(400, "Missing required argument: name")
    if not isinstance(name, str):
        raise HttpError(400, "Argument 'name' must be a string")

    country = args.get("country")
    if country is None:
        raise HttpError(400, "Missing required argument: country")
    if not isinstance(country, str):
        raise HttpError(400, "Argument 'country' must be a string")

    rating = args.get("rating")
    if rating is None:
        raise HttpError(400, "Missing required argument: rating")
    if isinstance(rating, bool) or not isinstance(rating, (int, float)):
        raise HttpError(400, "Argument 'rating' must be a number")
    rating = float(rating)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO suppliers (name, country, rating) VALUES (?, ?, ?)",
            (name, country, rating),
        )
        conn.commit()
        supplier_id = cur.lastrowid
    finally:
        conn.close()

    return {"supplier_id": supplier_id}
