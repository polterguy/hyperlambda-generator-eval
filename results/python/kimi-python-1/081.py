import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        products_cols = {
            row[1] for row in conn.execute("PRAGMA table_info(products)")
        }
        shipment_cols = {
            row[1] for row in conn.execute("PRAGMA table_info(shipment_lines)")
        }
    finally:
        conn.close()

    shared = sorted(products_cols & shipment_cols)
    return {"shared": shared}
