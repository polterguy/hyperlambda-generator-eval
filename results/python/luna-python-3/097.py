from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "cap" not in args:
        raise HttpError(400, "Missing required argument: cap")

    value = args["cap"]
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise HttpError(400, "cap must be a decimal")

    try:
        cap = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "cap must be a decimal")

    if not cap.is_finite():
        raise HttpError(400, "cap must be a finite decimal")

    connection = __import__("sqlite3").connect(db_path("generator_eval"))
    try:
        row = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= ?",
            (str(cap),),
        ).fetchone()
        return {"count": row[0]}
    finally:
        connection.close()
