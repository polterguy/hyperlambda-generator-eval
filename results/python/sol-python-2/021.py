import sqlite3
from contextlib import closing
from datetime import datetime

from runtime import HttpError, db_path


def _date_parameter(args, name):
    value = args[name]
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise HttpError(400, f"{name} must be an ISO 8601 date or datetime")


def handle(args, request, response):
    filters = []
    parameters = []

    if "site.like" in args:
        site = args["site.like"]
        if not isinstance(site, str):
            raise HttpError(400, "site.like must be a string")
        filters.append("site LIKE ?")
        parameters.append(site)

    if "battery.eq" in args:
        battery = args["battery.eq"]
        if type(battery) is not int or not -(2**63) <= battery < 2**63:
            raise HttpError(400, "battery.eq must be a signed 64-bit integer")
        filters.append("battery = ?")
        parameters.append(battery)

    for name, condition in (
        ("taken.mt", "julianday(taken) > julianday(?)"),
        ("taken.lt", "julianday(taken) < julianday(?)"),
    ):
        if name in args:
            parameters.append(_date_parameter(args, name))
            filters.append(condition)

    query = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += " ORDER BY snapshot_id ASC"

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(query, parameters)]
