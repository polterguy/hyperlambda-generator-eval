import datetime
import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def _validate_title(value):
    if value is None:
        raise HttpError(400, "Missing mandatory argument: title")
    if not isinstance(value, str) or not value.strip():
        raise HttpError(400, "Argument 'title' must be a non-empty string")
    return value


def _validate_price(value):
    if value is None:
        raise HttpError(400, "Missing mandatory argument: price")
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "Argument 'price' must be a decimal number")
    try:
        price = Decimal(str(value))
    except InvalidOperation:
        raise HttpError(400, "Argument 'price' must be a valid decimal number")
    if not price.is_finite():
        raise HttpError(400, "Argument 'price' must be a finite decimal number")
    return float(price)


def _validate_added(value):
    if value is None:
        raise HttpError(400, "Missing mandatory argument: added")
    if not isinstance(value, str):
        raise HttpError(400, "Argument 'added' must be an ISO 8601 date string")
    try:
        parsed = datetime.date.fromisoformat(value)
    except ValueError:
        try:
            parsed = datetime.datetime.fromisoformat(value).date()
        except ValueError:
            raise HttpError(400, "Argument 'added' must be a valid ISO 8601 date")
    return parsed.isoformat()


def handle(args, request, response):
    title = _validate_title(args.get("title"))
    price = _validate_price(args.get("price"))
    added = _validate_added(args.get("added"))

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, price, added),
        )
        conn.commit()
        return {"id": cursor.lastrowid}
