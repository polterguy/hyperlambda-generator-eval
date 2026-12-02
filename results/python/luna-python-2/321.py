from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "supplier" not in args:
        raise HttpError(400, "Missing required argument: supplier")
    supplier = args["supplier"]
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "supplier must be an integer")

    if "total" not in args:
        raise HttpError(400, "Missing required argument: total")
    try:
        total = Decimal(str(args["total"]))
        if not total.is_finite():
            raise ValueError
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "total must be a finite decimal")

    conn = None
    try:
        conn = __import__("sqlite3").connect(db_path("generator_eval"), isolation_level=None)
        conn.execute("BEGIN")
        conn.execute(
            """
            INSERT INTO purchase_orders (supplier_id, status, total, placed)
            VALUES (?, ?, ?, ?)
            """,
            (supplier, "received", str(total), datetime.now().isoformat(sep=" ")),
        )
        result = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()[0]
    finally:
        if conn is not None:
            try:
                conn.rollback()
            finally:
                conn.close()

    return {"sum": result}
