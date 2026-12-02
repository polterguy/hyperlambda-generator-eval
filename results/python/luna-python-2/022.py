from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")

    if not isinstance(product, str) or not isinstance(warehouse, str):
        raise HttpError(400, "product and warehouse must both be supplied as strings")

    with __import__("sqlite3").connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, warehouse),
        )
        affected = cursor.rowcount

    return {"affected": affected}
