import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier_id = args.get("supplier_id")
    if supplier_id is None:
        raise HttpError(400, "missing mandatory argument: supplier_id")
    if isinstance(supplier_id, bool) or not isinstance(supplier_id, int):
        try:
            supplier_id = int(supplier_id)
        except (TypeError, ValueError):
            raise HttpError(400, "supplier_id must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HttpError(404, "no supplier found with the given supplier_id")

    name, country = row
    return {"label": f"{name} ({country})"}
