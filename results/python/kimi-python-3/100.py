import math
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            'SELECT AVG("battery") FROM "device_snapshots" WHERE "site" = ?',
            ("north",),
        ).fetchone()
    finally:
        conn.close()

    avg = row[0] if row else None
    if avg is None:
        return {"average": None}

    # Whole-number average, rounding half away from zero.
    if avg >= 0:
        average = int(math.floor(avg + 0.5))
    else:
        average = int(math.ceil(avg - 0.5))

    return {"average": average}
