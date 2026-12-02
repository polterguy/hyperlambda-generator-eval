import sqlite3

from runtime import db_path


def count_tables(db_name):
    conn = sqlite3.connect(db_path(db_name))
    try:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
        return cursor.fetchone()[0]
    finally:
        conn.close()


def handle(args, request, response):
    return {
        "chinook": count_tables("chinook"),
        "generator_eval": count_tables("generator_eval"),
    }
