import sqlite3
from datetime import datetime

from runtime import HttpError, path, virtual, db_path, log


def _parse_iso_date(value, name):
    if not isinstance(value, str):
        raise HttpError(400, 'Argument "{}" must be an ISO 8601 date string'.format(name))
    text = value.strip()
    if not text:
        raise HttpError(400, 'Argument "{}" must not be empty'.format(name))
    try:
        datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        raise HttpError(400, 'Argument "{}" is not a valid ISO 8601 date: {}'.format(name, value))
    return text


def _parse_long(value, name):
    if isinstance(value, bool):
        raise HttpError(400, 'Argument "{}" must be a long integer'.format(name))
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            pass
    raise HttpError(400, 'Argument "{}" must be a long integer'.format(name))


def handle(args, request, response):
    clauses = []
    params = []

    if "site.like" in args and args["site.like"] is not None:
        site_like = args["site.like"]
        if not isinstance(site_like, str):
            raise HttpError(400, 'Argument "site.like" must be a string')
        clauses.append("site LIKE ?")
        params.append(site_like)

    if "battery.eq" in args and args["battery.eq"] is not None:
        clauses.append("battery = ?")
        params.append(_parse_long(args["battery.eq"], "battery.eq"))

    if "taken.mt" in args and args["taken.mt"] is not None:
        clauses.append("taken > ?")
        params.append(_parse_iso_date(args["taken.mt"], "taken.mt"))

    if "taken.lt" in args and args["taken.lt"] is not None:
        clauses.append("taken < ?")
        params.append(_parse_iso_date(args["taken.lt"], "taken.lt"))

    sql = "SELECT snapshot_id, device, site, battery, taken FROM device_snapshots"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY snapshot_id ASC"

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(sql, params)
        rows = cursor.fetchall()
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
