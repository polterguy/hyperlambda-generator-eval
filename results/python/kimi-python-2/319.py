import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"), isolation_level=None)
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        cur.execute("CREATE TABLE scratch (n INTEGER)")
        cur.execute("INSERT INTO scratch (n) VALUES (1)")
        cur.execute("ROLLBACK")
        cur.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'scratch'"
        )
        exists = cur.fetchone()[0] > 0
    finally:
        conn.close()
    return {"exists": exists}
