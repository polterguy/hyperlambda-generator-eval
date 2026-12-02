import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    country = args.get("country")
    raw_total = args.get("total")

    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")
    if type(raw_total) not in (str, int, float, Decimal):
        raise HttpError(400, "total must be a finite decimal")
    try:
        total = Decimal(str(raw_total))
    except InvalidOperation:
        raise HttpError(400, "total must be a finite decimal") from None
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            supplier = connection.execute(
                "INSERT INTO suppliers (name, country) VALUES (?, ?)",
                (name, country),
            ).lastrowid
            order = connection.execute(
                """
                INSERT INTO purchase_orders (supplier_id, status, total, placed)
                VALUES (?, 'draft', ?, CURRENT_TIMESTAMP)
                """,
                (supplier, str(total)),
            ).lastrowid

    return {"supplier": supplier, "order": order}
