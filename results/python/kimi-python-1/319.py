import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # Take manual control of transactions so DDL is included in the
        # transaction and can be rolled back.
        conn.isolation_level = None
        cur = conn.cursor()
        try:
            cur.execute("BEGIN")
            cur.execute("CREATE TABLE IF NOT EXISTS scratch (n INTEGER)")
            cur.execute("INSERT INTO scratch (n) VALUES (1)")
            cur.execute("ROLLBACK")
        except sqlite3.Error:
            try:
                cur.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

        cur.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'scratch'"
        )
        exists = cur.fetchone()[0] > 0
    finally:
        conn.close()

    return {"exists": exists}
