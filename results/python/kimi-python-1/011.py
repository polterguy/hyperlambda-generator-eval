import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT country, COUNT(*) AS count "
            "FROM suppliers "
            "GROUP BY country "
            "ORDER BY count DESC, country ASC"
        )
        rows = cursor.fetchall()
    except sqlite3.Error as exc:
        log("error", "failed to query suppliers table", error=str(exc))
        raise HttpError(500, "failed to read suppliers")
    finally:
        conn.close()

    return [{"country": country, "count": count} for country, count in rows]
