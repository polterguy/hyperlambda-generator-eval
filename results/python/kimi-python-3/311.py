import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    # Mandatory "int" argument: product
    if "product" not in args or args["product"] is None:
        raise HttpError(400, "missing mandatory argument: product")
    product = args["product"]
    if isinstance(product, bool):
        raise HttpError(400, "product must be an integer")
    if isinstance(product, float) and product.is_integer():
        product = int(product)
    if not isinstance(product, int):
        raise HttpError(400, "product must be an integer")

    # Mandatory "decimal" argument: percent
    if "percent" not in args or args["percent"] is None:
        raise HttpError(400, "missing mandatory argument: percent")
    percent = args["percent"]
    if isinstance(percent, bool):
        raise HttpError(400, "percent must be a decimal number")
    if isinstance(percent, str):
        try:
            percent = float(percent)
        except ValueError:
            raise HttpError(400, "percent must be a decimal number")
    if not isinstance(percent, (int, float)):
        raise HttpError(400, "percent must be a decimal number")
    percent = float(percent)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # Single transaction: increase the price, then read it back.
        conn.execute(
            "UPDATE products SET price = price * (1 + ? / 100.0) WHERE product_id = ?",
            (percent, product),
        )
        row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?",
            (product,),
        ).fetchone()
        if row is None:
            conn.rollback()
            raise HttpError(404, "product not found")

        new_price = row[0]
        if new_price > 100:
            conn.rollback()
            return {"updated": False}

        conn.commit()
        return {"updated": True, "price": new_price}
    finally:
        conn.close()
