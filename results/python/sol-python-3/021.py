import sqlite3
from contextlib import closing
from datetime import date, datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    clauses = []
    values = []

    if "site.like" in args:
        value = args["site.like"]
        if not isinstance(value, str):
            raise HttpError(400, "site.like must be a string")
        clauses.append("site LIKE ?")
        values.append(value)

    if "battery.eq" in args:
        value = args["battery.eq"]
        if type(value) is not int or not -(2**63) <= value < 2**63:
            raise HttpError(400, "battery.eq must be a signed 64-bit integer")
        clauses.append("battery = ?")
        values.append(value)

    for name, clause in (("taken.mt", "taken > ?"), ("taken.lt", "taken < ?")):
        if name not in args:
            continue
        value = args[name]
        if not isinstance(value, str):
            raise HttpError(400, f"{name} must be an ISO 8601 date or datetime")
        try:
            date.fromisoformat(value)
        except ValueError:
            try:
                datetime.fromisoformat(value)
            except ValueError:
                raise HttpError(
                    400, f"{name} must be an ISO 8601 date or datetime"
                ) from None
        clauses.append(clause)
        values.append(value)

    query = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY snapshot_id ASC"

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(query, values)]
