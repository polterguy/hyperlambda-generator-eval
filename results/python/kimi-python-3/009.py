import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")

    if shipment_id is None:
        raise HttpError(400, "missing required argument: shipment_id")
    if isinstance(shipment_id, bool) or not isinstance(shipment_id, int):
        raise HttpError(400, "invalid argument: shipment_id must be a long integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT product_id, batch_no, qty "
            "FROM shipment_lines "
            "WHERE shipment_id = ? "
            "ORDER BY product_id ASC, batch_no ASC",
            (shipment_id,),
        )
        return [
            {
                "product_id": row["product_id"],
                "batch_no": row["batch_no"],
                "qty": row["qty"],
            }
            for row in cursor.fetchall()
        ]
    finally:
        conn.close()
