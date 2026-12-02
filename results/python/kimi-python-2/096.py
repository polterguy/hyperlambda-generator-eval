import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "Missing or invalid argument: country must be a string")

    min_rating = args.get("minRating")
    if isinstance(min_rating, bool) or not isinstance(min_rating, (int, float)):
        raise HttpError(400, "Missing or invalid argument: minRating must be a double")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT supplier_id, name, rating "
            "FROM suppliers "
            "WHERE country = ? AND rating >= ? "
            "ORDER BY supplier_id ASC",
            (country, float(min_rating)),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {"supplier_id": supplier_id, "name": name, "rating": rating}
        for supplier_id, name, rating in rows
    ]
