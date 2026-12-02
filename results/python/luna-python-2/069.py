import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "supplier_id" not in args:
        raise HttpError(400, "supplier_id is required")

    supplier_id = args["supplier_id"]
    if (
        isinstance(supplier_id, bool)
        or not isinstance(supplier_id, int)
        or not -(2**63) <= supplier_id < 2**63
    ):
        raise HttpError(400, "supplier_id must be a long integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()

    if row is None:
        raise HttpError(404, "Supplier not found")

    return {"label": f"{row[0]} ({row[1]})"}
