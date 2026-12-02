import sqlite3

from runtime import db_path


def handle(args, request, response):
    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute("SELECT name FROM suppliers ORDER BY name")
        return [row[0] for row in cursor.fetchall()]
    finally:
        connection.close()
