import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for field in ("name", "country", "rating"):
        if field not in args:
            raise HttpError(400, f"Missing required argument: {field}")

    for field in ("name", "country"):
        if not isinstance(args[field], str):
            raise HttpError(400, f"{field} must be a string")

    rating = args["rating"]
    if type(rating) not in (int, float):
        raise HttpError(400, "rating must be a finite number")
    try:
        rating = float(rating)
    except OverflowError:
        raise HttpError(400, "rating must be a finite number") from None
    if not math.isfinite(rating):
        raise HttpError(400, "rating must be a finite number")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            cursor = conn.execute(
                "INSERT INTO suppliers (name, country, rating) VALUES (?, ?, ?)",
                (args["name"], args["country"], rating),
            )
            supplier_id = cursor.lastrowid

    return {"supplier_id": supplier_id}
