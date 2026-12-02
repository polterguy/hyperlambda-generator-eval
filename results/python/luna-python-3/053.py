from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    raw_price = args.get("price")
    if isinstance(raw_price, bool) or raw_price is None:
        raise HttpError(400, "price must be a decimal")
    try:
        price = Decimal(str(raw_price))
        if not price.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a decimal")

    added = args.get("added")
    if not isinstance(added, str):
        raise HttpError(400, "added must be an ISO 8601 date")
    try:
        if "T" in added or "t" in added:
            datetime.fromisoformat(added.replace("Z", "+00:00").replace("z", "+00:00"))
        else:
            date.fromisoformat(added)
    except ValueError:
        raise HttpError(400, "added must be an ISO 8601 date")

    with __import__("sqlite3").connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, str(price), added),
        )
        product_id = cursor.lastrowid

    return {"id": product_id}
