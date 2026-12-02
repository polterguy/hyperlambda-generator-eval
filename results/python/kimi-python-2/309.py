import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path, log


def _require_string(args, key):
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise HttpError(
            400,
            f'Missing or invalid mandatory argument "{key}": expected a non-empty string',
        )
    return value


def _require_decimal(args, key):
    value = args.get(key)
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(
            400,
            f'Missing or invalid mandatory argument "{key}": expected a decimal number',
        )
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise HttpError(
            400,
            f'Missing or invalid mandatory argument "{key}": expected a decimal number',
        )
    if not number.is_finite():
        raise HttpError(
            400,
            f'Missing or invalid mandatory argument "{key}": expected a finite decimal number',
        )
    return number


def handle(args, request, response):
    name = _require_string(args, "name")
    country = _require_string(args, "country")
    total = _require_decimal(args, "total")

    placed = datetime.now().isoformat(timespec="seconds")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN")

        cursor.execute(
            "INSERT INTO suppliers (name, country) VALUES (?, ?)",
            (name, country),
        )
        supplier_id = cursor.lastrowid

        columns = {row[1] for row in cursor.execute("PRAGMA table_info(purchase_orders)")}
        supplier_column = "supplier_id" if "supplier_id" in columns else "supplier"
        cursor.execute(
            f"INSERT INTO purchase_orders ({supplier_column}, status, total, placed) "
            "VALUES (?, ?, ?, ?)",
            (supplier_id, "draft", str(total), placed),
        )
        order_id = cursor.lastrowid

        connection.commit()
    except Exception:
        connection.rollback()
        log("error", "Failed to create supplier and purchase order", supplier=name)
        raise
    finally:
        connection.close()

    log("info", "Created supplier and purchase order", supplier=supplier_id, order=order_id)
    return {"supplier": supplier_id, "order": order_id}
