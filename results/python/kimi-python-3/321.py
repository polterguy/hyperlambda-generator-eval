import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def _require_int(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, "missing mandatory argument: %s" % name)
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, "argument %s must be an integer" % name)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            pass
    raise HttpError(400, "argument %s must be an integer" % name)


def _require_decimal(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, "missing mandatory argument: %s" % name)
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, "argument %s must be a decimal number" % name)
    if isinstance(value, (int, float, str)):
        try:
            return Decimal(str(value).strip() if isinstance(value, str) else str(value))
        except InvalidOperation:
            pass
    raise HttpError(400, "argument %s must be a decimal number" % name)


def handle(args, request, response):
    supplier = _require_int(args, "supplier")
    total = _require_decimal(args, "total")

    placed = datetime.now().isoformat(sep=" ", timespec="seconds")

    conn = sqlite3.connect(db_path("generator_eval"))
    conn.isolation_level = None  # manual transaction control
    try:
        conn.execute("BEGIN")
        conn.execute(
            "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
            "VALUES (?, ?, ?, ?)",
            (supplier, "received", float(total), placed),
        )
        row = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()
        total_sum = row[0] if row else None
    finally:
        conn.rollback()
        conn.close()

    return {"sum": total_sum}
