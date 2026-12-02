import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    supplier_id = args.get("supplier_id")
    if supplier_id is None:
        raise HttpError(400, "Missing mandatory argument: supplier_id")
    if isinstance(supplier_id, bool) or not isinstance(supplier_id, int):
        try:
            supplier_id = int(str(supplier_id).strip())
        except (ValueError, TypeError):
            raise HttpError(400, "Invalid supplier_id: must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        )
        row = cur.fetchone()
    finally:
        conn.close()

    if row is None:
        raise HttpError(404, "Supplier not found")

    name, country = row
    return {"label": f"{name} ({country})"}
