import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        products = {row[1] for row in conn.execute("PRAGMA table_xinfo('products')")}
        shipment_lines = {
            row[1] for row in conn.execute("PRAGMA table_xinfo('shipment_lines')")
        }

    return {"shared": sorted(products & shipment_lines)}
