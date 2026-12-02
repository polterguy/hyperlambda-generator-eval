import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier_id = args.get("supplier_id")
    if supplier_id is None:
        raise HttpError(400, "Missing required argument: supplier_id")
    if isinstance(supplier_id, bool) or not isinstance(supplier_id, int):
        # Accept integer-like strings as well
        if isinstance(supplier_id, str) and supplier_id.strip().lstrip("+-").isdigit():
            supplier_id = int(supplier_id.strip())
        else:
            raise HttpError(400, "Invalid argument: supplier_id must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        raise HttpError(404, f"No supplier found with supplier_id {supplier_id}")

    name, country = row
    return {"label": f"{name} ({country})"}
