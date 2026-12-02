import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for key in ("name", "country"):
        if not isinstance(args.get(key), str):
            raise HttpError(400, f"{key} is required and must be a string")

    rating = args.get("rating")
    if type(rating) not in (int, float):
        raise HttpError(400, "rating is required and must be a finite number")
    try:
        rating = float(rating)
    except OverflowError:
        raise HttpError(400, "rating must be a finite number") from None
    if not math.isfinite(rating):
        raise HttpError(400, "rating must be a finite number")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            supplier_id = connection.execute(
                "INSERT INTO suppliers (name, country, rating) "
                "VALUES (?, ?, ?) RETURNING supplier_id",
                (args["name"], args["country"], rating),
            ).fetchone()[0]

    return {"supplier_id": supplier_id}
