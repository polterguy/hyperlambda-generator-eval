import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    min_rating = args.get("minRating")

    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")
    if isinstance(min_rating, bool) or not isinstance(min_rating, (int, float)):
        raise HttpError(400, "minRating must be a number")
    if not math.isfinite(min_rating):
        raise HttpError(400, "minRating must be finite")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT supplier_id, name, rating
            FROM suppliers
            WHERE country = ? AND rating >= ?
            ORDER BY supplier_id ASC
            """,
            (country, min_rating),
        ).fetchall()

    return [dict(row) for row in rows]
