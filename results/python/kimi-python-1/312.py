import sqlite3

from runtime import HttpError, db_path, log


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str) or not country.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: country")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute(
            """
            SELECT name, rating
            FROM suppliers
            WHERE country = :country
            ORDER BY rating DESC
            """,
            {"country": country},
        )
        rows = cursor.fetchall()
    except sqlite3.Error as exc:
        log("error", "database query failed", error=str(exc))
        raise HttpError(500, "Database query failed")
    finally:
        connection.close()

    log("info", "suppliers fetched", country=country, count=len(rows))
    return [{"name": name, "rating": rating} for name, rating in rows]
