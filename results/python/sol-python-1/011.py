import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        return [
            {"country": country, "count": count}
            for country, count in conn.execute("""
                SELECT country, COUNT(*) AS supplier_count
                FROM suppliers
                GROUP BY country
                ORDER BY supplier_count DESC, country ASC
            """)
        ]
