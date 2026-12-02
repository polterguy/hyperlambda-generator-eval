import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO audit_log (happened, actor, action) VALUES (?, ?, ?)",
            ("2026-07-01 08:00:00", "system", "cleanup"),
        )
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM audit_log")
        rows = cur.fetchone()[0]
    finally:
        conn.close()
    return {"rows": rows}
