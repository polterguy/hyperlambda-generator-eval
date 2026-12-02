import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def _to_long(name, value, required):
    if value is None:
        if required:
            raise HttpError(400, "missing mandatory argument: " + name)
        return None
    if isinstance(value, bool):
        raise HttpError(400, "argument " + name + " must be a long integer")
    try:
        return int(value)
    except (TypeError, ValueError):
        raise HttpError(400, "argument " + name + " must be a long integer")


def handle(args, request, response):
    shipment_id = _to_long("shipment_id", args.get("shipment_id"), True)
    product_id = _to_long("product_id", args.get("product_id"), True)
    batch_no = _to_long("batch_no", args.get("batch_no"), True)
    qty = _to_long("qty", args.get("qty"), False)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        table_columns = [row[1] for row in conn.execute("PRAGMA table_info(shipment_lines)")]
        if not table_columns:
            raise HttpError(500, "shipment_lines table not found")

        data = {
            "shipment_id": shipment_id,
            "product_id": product_id,
            "batch_no": batch_no,
        }
        if qty is not None:
            data["qty"] = qty

        cols = [c for c in data if c in table_columns]
        for key in ("shipment_id", "product_id", "batch_no"):
            if key not in cols:
                raise HttpError(500, "column " + key + " not found in shipment_lines")

        sql = "INSERT INTO shipment_lines ({}) VALUES ({})".format(
            ", ".join(cols), ", ".join("?" for _ in cols)
        )
        conn.execute(sql, [data[c] for c in cols])
        conn.commit()
        log(
            "info",
            "inserted shipment line",
            shipment_id=shipment_id,
            product_id=product_id,
            batch_no=batch_no,
        )
    finally:
        conn.close()

    return {
        "shipment_id": shipment_id,
        "product_id": product_id,
        "batch_no": batch_no,
    }
