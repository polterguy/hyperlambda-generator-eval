from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    conn.row_factory = sqlite3.Row
    try:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()

        results = []
        pk_cache = {}

        for table_row in tables:
            referencing_table = table_row["name"]
            escaped_name = referencing_table.replace('"', '""')
            foreign_keys = conn.execute(
                f'PRAGMA foreign_key_list("{escaped_name}")'
            ).fetchall()

            for fk in foreign_keys:
                if (fk["table"] or "").casefold() != "products":
                    continue

                referenced_column = fk["to"]
                if referenced_column is None:
                    referenced_table = fk["table"]
                    if referenced_table not in pk_cache:
                        escaped_ref = referenced_table.replace('"', '""')
                        columns = conn.execute(
                            f'PRAGMA table_info("{escaped_ref}")'
                        ).fetchall()
                        pk_cache[referenced_table] = {
                            column["pk"]: column["name"]
                            for column in columns
                            if column["pk"]
                        }
                    referenced_column = pk_cache[referenced_table].get(
                        fk["seq"]
                    )

                results.append(
                    {
                        "table": referencing_table,
                        "from": fk["from"],
                        "to": referenced_column,
                    }
                )

        return results
    finally:
        conn.close()
