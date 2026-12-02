import datetime
import sqlite3

from runtime import HttpError, db_path


def _validate_date(value, name):
    if not isinstance(value, str):
        raise HttpError(400, f"{name} must be an ISO 8601 date string")
    try:
        datetime.datetime.fromisoformat(value)
    except ValueError:
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            raise HttpError(400, f"{name} is not a valid ISO 8601 date")
    return value


def _validate_long(value, name):
    if isinstance(value, bool):
        raise HttpError(400, f"{name} must be a long")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            pass
    raise HttpError(400, f"{name} must be a long")


def handle(args, request, response):
    clauses = []
    params = []

    if "site.like" in args:
        site_like = args["site.like"]
        if not isinstance(site_like, str):
            raise HttpError(400, "site.like must be a string")
        clauses.append("site LIKE ?")
        params.append(site_like)

    if "battery.eq" in args:
        clauses.append("battery = ?")
        params.append(_validate_long(args["battery.eq"], "battery.eq"))

    if "taken.mt" in args:
        clauses.append("taken > ?")
        params.append(_validate_date(args["taken.mt"], "taken.mt"))

    if "taken.lt" in args:
        clauses.append("taken < ?")
        params.append(_validate_date(args["taken.lt"], "taken.lt"))

    sql = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY snapshot_id ASC"

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    return [
        {
            "snapshot_id": row[0],
            "device": row[1],
            "site": row[2],
            "battery": row[3],
            "taken": row[4],
        }
        for row in rows
    ]
