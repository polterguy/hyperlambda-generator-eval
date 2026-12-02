import sqlite3
from contextlib import closing
from datetime import date, datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    conditions = []
    values = []

    if "site.like" in args:
        site = args["site.like"]
        if not isinstance(site, str):
            raise HttpError(400, "site.like must be a string")
        conditions.append("site LIKE ?")
        values.append(site)

    if "battery.eq" in args:
        battery = args["battery.eq"]
        if type(battery) is not int or not -(2**63) <= battery < 2**63:
            raise HttpError(400, "battery.eq must be a signed 64-bit integer")
        conditions.append("battery = ?")
        values.append(battery)

    for name, condition in (
        ("taken.mt", "julianday(taken) > julianday(?)"),
        ("taken.lt", "julianday(taken) < julianday(?)"),
    ):
        if name not in args:
            continue
        value = args[name]
        if not isinstance(value, str):
            raise HttpError(400, f"{name} must be an ISO 8601 date or datetime")
        try:
            try:
                normalized = date.fromisoformat(value).isoformat()
            except ValueError:
                normalized = datetime.fromisoformat(value).isoformat()
        except ValueError:
            raise HttpError(400, f"{name} must be an ISO 8601 date or datetime") from None
        conditions.append(condition)
        values.append(normalized)

    query = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY snapshot_id ASC"

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(query, values)]
