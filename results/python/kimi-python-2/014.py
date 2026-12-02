import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        conn = sqlite3.connect(db_path("generator_eval"))
    except Exception:
        raise HttpError(500, "could not open database")

    try:
        cur = conn.execute('SELECT MIN("price"), MAX("price") FROM "products"')
        cheapest, priciest = cur.fetchone()
    except sqlite3.Error as exc:
        raise HttpError(500, f"database query failed: {exc}")
    finally:
        conn.close()

    return {"cheapest": cheapest, "priciest": priciest}
