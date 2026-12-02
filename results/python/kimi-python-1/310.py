import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def _require_int(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing required argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            pass
    raise HttpError(400, f"Argument '{name}' must be an integer")


def _require_decimal(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing required argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be a decimal number")
    if isinstance(value, (int, float, str)):
        try:
            dec = Decimal(str(value).strip())
        except (InvalidOperation, ValueError):
            raise HttpError(400, f"Argument '{name}' must be a decimal number")
        if not dec.is_finite():
            raise HttpError(400, f"Argument '{name}' must be a finite decimal number")
        return dec
    raise HttpError(400, f"Argument '{name}' must be a decimal number")


def handle(args, request, response):
    supplier = _require_int(args, "supplier")
    total = _require_decimal(args, "total")

    placed = datetime.now().isoformat()

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # A single transaction: the context manager commits on success and
        # rolls back if the HttpError below propagates out of the block.
        with conn:
            cur = conn.execute(
                "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
                "VALUES (?, ?, ?, ?)",
                (supplier, "draft", float(total), placed),
            )
            order_id = cur.lastrowid
            if total < 0:
                raise HttpError(400, "Total cannot be negative")
    finally:
        conn.close()

    return {"order": order_id}
