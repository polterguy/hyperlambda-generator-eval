import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("product", "from", "to"):
        if not isinstance(args.get(name), str):
            raise HttpError(400, f"{name} must be a string")

    qty = args.get("qty")
    if type(qty) is not int or qty < 0:
        raise HttpError(400, "qty must be a non-negative integer")

    product = args["product"]
    source = args["from"]
    destination = args["to"]

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        select_stock = """
            SELECT qty FROM stock_levels
            WHERE product = ? AND warehouse = ?
        """
        source_row = conn.execute(select_stock, (product, source)).fetchone()
        if source_row is None:
            raise HttpError(404, "Source stock row not found")
        if source_row[0] < qty:
            raise HttpError(400, "Not enough stock")

        if source == destination:
            return {"from": source_row[0], "to": source_row[0]}

        destination_row = conn.execute(
            select_stock, (product, destination)
        ).fetchone()
        if destination_row is None:
            raise HttpError(404, "Destination stock row not found")

        source_qty = source_row[0] - qty
        destination_qty = destination_row[0] + qty
        if destination_qty > 2**63 - 1:
            raise HttpError(400, "Destination quantity is too large")

        conn.executemany(
            """
            UPDATE stock_levels SET qty = ?
            WHERE product = ? AND warehouse = ?
            """,
            [(source_qty, product, source), (destination_qty, product, destination)],
        )
        return {"from": source_qty, "to": destination_qty}
