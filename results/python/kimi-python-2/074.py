import csv
import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    # Read all rows from the "suppliers" table.
    try:
        conn = sqlite3.connect(db_path("generator_eval"))
        try:
            cursor = conn.execute("SELECT * FROM suppliers")
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        log("error", "Failed to read suppliers table", error=str(exc))
        raise HttpError(500, f"Failed to read suppliers table: {exc}")

    # Write the result as CSV (header line plus one line per row).
    csv_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/suppliers.csv"
    )
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    # Read the saved file back and count its text lines, header included.
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    lines = len(content.splitlines())

    log("info", "suppliers.csv written", path=virtual(csv_path), lines=lines)

    return {"lines": lines}
