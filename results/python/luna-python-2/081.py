import sqlite3
from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.cursor()
        products = {row[1] for row in cursor.execute('PRAGMA table_info("products")')}
        shipment_lines = {
            row[1] for row in cursor.execute('PRAGMA table_info("shipment_lines")')
        }
        return {"shared": sorted(products & shipment_lines)}
    finally:
        conn.close()
