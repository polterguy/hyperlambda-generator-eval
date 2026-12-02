from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    import sqlite3

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        conn.execute("CREATE TABLE scratch (n INTEGER)")
        conn.execute("INSERT INTO scratch (n) VALUES (1)")
        conn.rollback()

        row = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            ("scratch",),
        ).fetchone()
        return {"exists": row is not None}
    finally:
        conn.close()
