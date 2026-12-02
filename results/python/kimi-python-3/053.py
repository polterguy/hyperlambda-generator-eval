import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "invalid arguments")

    title = args.get("title")
    if not isinstance(title, str) or not title:
        raise HttpError(400, "missing or invalid argument: title")

    if "price" not in args:
        raise HttpError(400, "missing or invalid argument: price")
    raw_price = args["price"]
    if isinstance(raw_price, bool) or not isinstance(raw_price, (int, float, str)):
        raise HttpError(400, "missing or invalid argument: price")
    try:
        price = Decimal(str(raw_price))
    except InvalidOperation:
        raise HttpError(400, "missing or invalid argument: price")
    if not price.is_finite():
        raise HttpError(400, "missing or invalid argument: price")

    added = args.get("added")
    if not isinstance(added, str):
        raise HttpError(400, "missing or invalid argument: added")
    try:
        added_date = date.fromisoformat(added)
    except ValueError:
        raise HttpError(400, "missing or invalid argument: added")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, str(price), added_date.isoformat()),
        )
        conn.commit()
        new_id = cur.lastrowid
    finally:
        conn.close()

    return {"id": new_id}
