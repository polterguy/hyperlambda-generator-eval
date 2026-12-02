import datetime
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    filters = []
    params = []

    site_like = args.get("site.like")
    if "site.like" in args:
        if not isinstance(site_like, str):
            raise HttpError(400, "site.like must be a string")
        filters.append("site LIKE ?")
        params.append(site_like)

    battery_eq = args.get("battery.eq")
    if "battery.eq" in args:
        if isinstance(battery_eq, bool) or not isinstance(battery_eq, int):
            raise HttpError(400, "battery.eq must be an integer")
        if not -(2**63) <= battery_eq < 2**63:
            raise HttpError(400, "battery.eq is out of range")
        filters.append("battery = ?")
        params.append(battery_eq)

    for key, operator in (("taken.mt", ">"), ("taken.lt", "<")):
        if key in args:
            value = args[key]
            if not isinstance(value, str):
                raise HttpError(400, f"{key} must be an ISO 8601 date")
            try:
                datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                try:
                    datetime.date.fromisoformat(value)
                except ValueError:
                    raise HttpError(400, f"{key} must be an ISO 8601 date")
            filters.append(f"taken {operator} ?")
            params.append(value)

    query = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += " ORDER BY snapshot_id ASC"

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]
