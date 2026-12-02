import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute(
                "INSERT INTO audit_log (happened, actor, action) VALUES (?, ?, ?)",
                ("2026-07-01 08:00:00", "system", "cleanup"),
            )
            rows = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
    return {"rows": rows}
