import os
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def _count_tables(db_name):
    real_path = db_path(db_name)
    if not os.path.exists(real_path):
        raise HttpError(404, f"Database not found: {db_name}")

    conn = sqlite3.connect(real_path)
    try:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master "
            "WHERE type = 'table' AND substr(name, 1, 7) <> 'sqlite_'"
        )
        return cursor.fetchone()[0]
    finally:
        conn.close()


def handle(args, request, response):
    chinook_count = _count_tables("chinook")
    generator_eval_count = _count_tables("generator_eval")

    log(
        "info",
        "Counted database tables",
        chinook=chinook_count,
        generator_eval=generator_eval_count,
    )

    return {
        "chinook": chinook_count,
        "generator_eval": generator_eval_count,
    }
