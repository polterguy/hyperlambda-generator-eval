import json
import os

import requests

from runtime import HttpError, path, virtual, db_path, log


URL = "https://jsonplaceholder.typicode.com/users"
TARGET = "/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to fetch users: {e}")

    try:
        users = resp.json()
    except ValueError:
        raise HttpError(502, "The response was not valid JSON")

    if not isinstance(users, list):
        raise HttpError(502, "Expected a JSON array of users")

    names = []
    for user in users:
        if not isinstance(user, dict) or "name" not in user:
            raise HttpError(502, "A user entry was missing the 'name' field")
        names.append(user["name"])

    real_path = path(TARGET)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as f:
        json.dump(names, f)

    log("info", "Wrote usernames", count=len(names), file=TARGET)

    return {"count": len(names)}
