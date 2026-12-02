import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def table_columns(conn, table_name):
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    return {row[1] for row in cursor.fetchall()}


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        products_columns = table_columns(conn, "products")
        shipment_lines_columns = table_columns(conn, "shipment_lines")
    finally:
        conn.close()

    shared = sorted(products_columns & shipment_lines_columns)
    return {"shared": shared}
