import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("product", "warehouse"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"'{name}' is required and must be a string.")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM stock_levels WHERE product = ? AND warehouse = ?",
                (args["product"], args["warehouse"]),
            )
            affected = cursor.rowcount

    return {"affected": affected}
