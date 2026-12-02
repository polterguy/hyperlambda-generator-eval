import re
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def handle(args, request, response):
    cap = args.get("cap")
    if type(cap) not in (str, int, float):
        raise HttpError(400, "cap must be a finite decimal number")

    cap = str(cap).strip()
    if not _DECIMAL.fullmatch(cap):
        raise HttpError(400, "cap must be a finite decimal number")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        (count,) = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= CAST(? AS NUMERIC)",
            (cap,),
        ).fetchone()

    return {"count": count}
