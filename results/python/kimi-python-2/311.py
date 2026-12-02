import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "product" not in args:
        raise HttpError(400, "missing mandatory argument: product")
    product = args["product"]
    if isinstance(product, bool) or not isinstance(product, int):
        raise HttpError(400, "argument 'product' must be an integer")

    if "percent" not in args:
        raise HttpError(400, "missing mandatory argument: percent")
    percent = args["percent"]
    if isinstance(percent, bool) or not isinstance(percent, (int, float)):
        raise HttpError(400, "argument 'percent' must be a decimal number")
    percent = float(percent)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cur = conn.execute(
            "UPDATE products SET price = price * (1 + ? / 100.0) WHERE product_id = ?",
            (percent, product),
        )
        if cur.rowcount == 0:
            conn.rollback()
            raise HttpError(404, "product not found")

        row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?", (product,)
        ).fetchone()
        new_price = row[0]

        if new_price > 100:
            conn.rollback()
            log("info", "price increase rolled back", product=product, price=new_price)
            return {"updated": False}

        conn.commit()
        return {"updated": True, "price": new_price}
    except HttpError:
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
