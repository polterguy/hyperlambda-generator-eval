from datetime import date, datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    filters = []
    values = []

    if "site.like" in args:
        site = args["site.like"]
        if not isinstance(site, str):
            raise HttpError(400, "site.like must be a string")
        filters.append('"site" LIKE ?')
        values.append(site)

    if "battery.eq" in args:
        battery = args["battery.eq"]
        if isinstance(battery, bool) or not isinstance(battery, int):
            raise HttpError(400, "battery.eq must be an integer")
        if not -(2**63) <= battery < 2**63:
            raise HttpError(400, "battery.eq is out of range")
        filters.append('"battery" = ?')
        values.append(battery)

    for key, operator in (("taken.mt", ">"), ("taken.lt", "<")):
        if key in args:
            taken = args[key]
            if not isinstance(taken, str):
                raise HttpError(400, f"{key} must be an ISO 8601 date string")
            try:
                try:
                    datetime.fromisoformat(taken.replace("Z", "+00:00"))
                except ValueError:
                    date.fromisoformat(taken)
            except ValueError:
                raise HttpError(400, f"{key} must be an ISO 8601 date string")
            filters.append(f'"taken" {operator} ?')
            values.append(taken)

    query = 'SELECT "snapshot_id", "device", "site", "battery", "taken" FROM "device_snapshots"'
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += ' ORDER BY "snapshot_id" ASC'

    connection = None
    try:
        connection = __import__("sqlite3").connect(db_path("generator_eval"))
        connection.row_factory = __import__("sqlite3").Row
        rows = connection.execute(query, values).fetchall()
        return [dict(row) for row in rows]
    finally:
        if connection is not None:
            connection.close()
