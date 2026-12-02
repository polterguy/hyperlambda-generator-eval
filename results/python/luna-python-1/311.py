from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product" not in args or "percent" not in args:
        raise HttpError(400, "product and percent are required")

    product = args["product"]
    if isinstance(product, bool) or not isinstance(product, int):
        raise HttpError(400, "product must be an integer")

    percent_value = args["percent"]
    if isinstance(percent_value, bool):
        raise HttpError(400, "percent must be a decimal")
    try:
        percent = Decimal(str(percent_value))
        if not percent.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "percent must be a decimal")

    import sqlite3

    conn = sqlite3.connect(db_path("generator_eval"), isolation_level=None)
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?", (product,)
        ).fetchone()

        if row is None:
            conn.execute("ROLLBACK")
            return {"updated": False}

        try:
            old_price = Decimal(str(row[0]))
            new_price = old_price * (Decimal("1") + percent / Decimal("100"))
        except (InvalidOperation, ValueError, TypeError):
            conn.execute("ROLLBACK")
            raise

        conn.execute(
            "UPDATE products SET price = ? WHERE product_id = ?",
            (str(new_price), product),
        )
        updated_row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?", (product,)
        ).fetchone()

        if updated_row is None:
            conn.execute("ROLLBACK")
            return {"updated": False}

        read_price = Decimal(str(updated_row[0]))
        if read_price > Decimal("100"):
            conn.execute("ROLLBACK")
            return {"updated": False}

        conn.execute("COMMIT")
        return {"updated": True, "price": float(read_price)}
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()
