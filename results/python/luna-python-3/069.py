from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    supplier_id = args.get("supplier_id")
    if isinstance(supplier_id, bool) or not isinstance(supplier_id, int):
        raise HttpError(400, "supplier_id must be an integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT name, country FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()

    if row is None:
        raise HttpError(404, "Supplier not found")

    return {"label": f"{row['name']}\n({row['country']})"}
