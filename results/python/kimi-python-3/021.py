import sqlite3
from datetime import datetime

from runtime import HttpError, path, virtual, db_path, log


def _validate_string(name, value):
    if not isinstance(value, str):
        raise HttpError(400, 'Argument "%s" must be a string' % name)
    return value


def _validate_long(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, 'Argument "%s" must be a long integer' % name)
    return value


def _validate_date(name, value):
    if not isinstance(value, str):
        raise HttpError(400, 'Argument "%s" must be an ISO 8601 date string' % name)
    text = value.strip()
    candidate = text
    if candidate.endswith(("Z", "z")):
        candidate = candidate[:-1] + "+00:00"
    try:
        datetime.fromisoformat(candidate)
    except ValueError:
        raise HttpError(400, 'Argument "%s" must be a valid ISO 8601 date' % name)
    return text


def handle(args, request, response):
    args = args or {}

    clauses = []
    params = []

    if "site.like" in args and args["site.like"] is not None:
        clauses.append("site LIKE ?")
        params.append(_validate_string("site.like", args["site.like"]))

    if "battery.eq" in args and args["battery.eq"] is not None:
        clauses.append("battery = ?")
        params.append(_validate_long("battery.eq", args["battery.eq"]))

    if "taken.mt" in args and args["taken.mt"] is not None:
        clauses.append("taken > ?")
        params.append(_validate_date("taken.mt", args["taken.mt"]))

    if "taken.lt" in args and args["taken.lt"] is not None:
        clauses.append("taken < ?")
        params.append(_validate_date("taken.lt", args["taken.lt"]))

    sql = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY snapshot_id ASC"

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute(sql, params)
        rows = cursor.fetchall()
    finally:
        connection.close()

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
