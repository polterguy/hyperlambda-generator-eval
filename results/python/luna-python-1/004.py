import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    for field in ("name", "country", "rating"):
        if field not in args:
            raise HttpError(400, f"Missing required argument: {field}")

    name = args["name"]
    country = args["country"]
    rating = args["rating"]

    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")
    if isinstance(rating, bool) or not isinstance(rating, (int, float)):
        raise HttpError(400, "rating must be a number")
    if not math.isfinite(rating):
        raise HttpError(400, "rating must be finite")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "INSERT INTO suppliers (name, country, rating) VALUES (?, ?, ?)",
            (name, country, rating),
        )
        supplier_id = cursor.lastrowid

    return {"supplier_id": supplier_id}
