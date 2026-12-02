from runtime import db_path


def handle(args, request, response):
    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cheapest, priciest = conn.execute(
            "SELECT MIN(price), MAX(price) FROM products"
        ).fetchone()

    return {"cheapest": cheapest, "priciest": priciest}
