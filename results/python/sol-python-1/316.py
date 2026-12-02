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
    select_qty = "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?"
    update_qty = "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?"

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        source_row = conn.execute(select_qty, (product, source)).fetchone()
        if source_row is None:
            raise HttpError(404, "Source stock row not found")

        source_qty = source_row[0]
        if source_qty - qty < 0:
            raise HttpError(400, "Not enough stock")

        if source == destination:
            return {source: source_qty}

        destination_row = conn.execute(select_qty, (product, destination)).fetchone()
        if destination_row is None:
            raise HttpError(404, "Destination stock row not found")

        new_source_qty = source_qty - qty
        new_destination_qty = destination_row[0] + qty
        if new_destination_qty > 2**63 - 1:
            raise HttpError(400, "Destination quantity is too large")

        conn.execute(update_qty, (new_source_qty, product, source))
        conn.execute(update_qty, (new_destination_qty, product, destination))

    return {source: new_source_qty, destination: new_destination_qty}
