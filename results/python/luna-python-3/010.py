from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            conn.execute(
                "INSERT INTO audit_log (happened, actor, action) VALUES (?, ?, ?)",
                ("2026-07-01 08:00:00", "system", "cleanup"),
            )
            rows = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
        return {"rows": rows}
    except sqlite3.Error as exc:
        log("error", "Failed to append audit log entry", error=str(exc))
        raise HttpError(500, "Failed to append audit log entry")
