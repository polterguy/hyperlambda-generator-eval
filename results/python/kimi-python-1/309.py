import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path, log


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name.strip():
        raise HttpError(400, "mandatory argument 'name' must be a non-empty string")

    country = args.get("country")
    if not isinstance(country, str) or not country.strip():
        raise HttpError(400, "mandatory argument 'country' must be a non-empty string")

    total = args.get("total")
    if total is None or isinstance(total, bool):
        raise HttpError(400, "mandatory argument 'total' must be a decimal")
    try:
        total_dec = Decimal(str(total))
    except InvalidOperation:
        raise HttpError(400, "mandatory argument 'total' must be a decimal")
    if not total_dec.is_finite():
        raise HttpError(400, "mandatory argument 'total' must be a finite decimal")

    placed = datetime.now().isoformat(sep=" ", timespec="seconds")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # Discover the foreign-key column referencing suppliers, with a sane default.
        fk_rows = conn.execute("PRAGMA foreign_key_list(purchase_orders)").fetchall()
        supplier_col = next(
            (row[3] for row in fk_rows if row[2] == "suppliers"), "supplier_id"
        )

        # Both inserts run in a single transaction: committed together or not at all.
        with conn:
            cur = conn.execute(
                "INSERT INTO suppliers (name, country) VALUES (?, ?)",
                (name, country),
            )
            supplier_id = cur.lastrowid

            cur = conn.execute(
                f"INSERT INTO purchase_orders ({supplier_col}, status, total, placed) "
                "VALUES (?, ?, ?, ?)",
                (supplier_id, "draft", str(total_dec), placed),
            )
            order_id = cur.lastrowid
    except sqlite3.Error as exc:
        log("error", "failed to insert supplier and purchase order", error=str(exc))
        raise HttpError(500, "database operation failed")
    finally:
        conn.close()

    log(
        "info",
        "created supplier and purchase order",
        supplier=supplier_id,
        order=order_id,
    )
    return {"supplier": supplier_id, "order": order_id}
