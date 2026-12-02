import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    # Mandatory argument: product_id (long)
    if "product_id" not in args or args["product_id"] is None:
        raise HttpError(400, "product_id is required")

    product_id = args["product_id"]
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        try:
            product_id = int(product_id)
        except (TypeError, ValueError):
            raise HttpError(400, "product_id must be an integer")

    # Optional arguments
    title = args.get("title")
    price = args.get("price")

    if title is not None and not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    if price is not None:
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            try:
                price = float(price)
            except (TypeError, ValueError):
                raise HttpError(400, "price must be a decimal")

    # Build the UPDATE using only the columns actually supplied.
    sets = []
    params = []
    if title is not None:
        sets.append("title = ?")
        params.append(title)
    if price is not None:
        sets.append("price = ?")
        params.append(price)

    if not sets:
        return {"affected": 0}

    params.append(product_id)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "UPDATE products SET {} WHERE product_id = ?".format(", ".join(sets)),
            params,
        )
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    return {"affected": affected}
