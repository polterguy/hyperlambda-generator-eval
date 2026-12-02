import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier_id = args.get("supplier_id")
    if type(supplier_id) is not int or not -(2**63) <= supplier_id < 2**63:
        raise HttpError(400, "supplier_id must be a signed 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        row = connection.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()

    if row is None:
        raise HttpError(404, "Supplier not found")

    name, country = row
    return {"label": f"{name} ({country})"}
