import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")

    min_rating = args.get("minRating")
    if type(min_rating) not in (int, float):
        raise HttpError(400, "minRating must be a finite number")
    try:
        min_rating = float(min_rating)
    except OverflowError:
        raise HttpError(400, "minRating must be a finite number") from None
    if not math.isfinite(min_rating):
        raise HttpError(400, "minRating must be a finite number")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT supplier_id, name, rating
            FROM suppliers
            WHERE country = ? AND rating >= ?
            ORDER BY supplier_id ASC
            """,
            (country, min_rating),
        )
        return [dict(row) for row in rows]
