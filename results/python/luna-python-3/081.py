from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            products = {
                row[1] for row in conn.execute('PRAGMA table_info("products")')
            }
            shipment_lines = {
                row[1] for row in conn.execute('PRAGMA table_info("shipment_lines")')
            }
        return {"shared": sorted(products & shipment_lines)}
    except sqlite3.Error as exc:
        log("error", "Failed to read table definitions", error=str(exc))
        raise HttpError(500, "Could not read table definitions")
