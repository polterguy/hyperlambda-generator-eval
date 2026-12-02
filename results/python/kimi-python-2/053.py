import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

from dateutil import parser as dateutil_parser

from runtime import HttpError, db_path, log


def _parse_price(value):
    if value is None or isinstance(value, bool):
        raise HttpError(400, "Argument 'price' is required and must be a decimal number")
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'price' is required and must be a decimal number")
    if not price.is_finite():
        raise HttpError(400, "Argument 'price' must be a finite decimal number")
    return price


def _parse_added(value):
    if value is None or not isinstance(value, str):
        raise HttpError(400, "Argument 'added' is required and must be an ISO 8601 date")
    try:
        return date.fromisoformat(value)
    except ValueError:
        pass
    try:
        return dateutil_parser.isoparse(value).date()
    except (ValueError, OverflowError):
        raise HttpError(400, "Argument 'added' must be a valid ISO 8601 date")


def handle(args, request, response):
    title = args.get("title")
    if title is None or not isinstance(title, str):
        raise HttpError(400, "Argument 'title' is required and must be a string")

    price = _parse_price(args.get("price"))
    added = _parse_added(args.get("added"))

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, str(price), added.isoformat()),
        )
        connection.commit()
        product_id = cursor.lastrowid
    finally:
        connection.close()

    log("info", "Inserted new product", id=product_id, title=title)

    return {"id": product_id}
