import json
import os

import requests

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://jsonplaceholder.typicode.com/users"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch users: {exc}")

    try:
        users = resp.json()
    except ValueError:
        raise HttpError(502, "The users endpoint did not return valid JSON")

    if not isinstance(users, list):
        raise HttpError(502, "Expected a JSON array of users")

    names = [user["name"] for user in users
             if isinstance(user, dict) and "name" in user]

    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(names, fh)

    log("info", "Wrote usernames to file", count=len(names), file=virtual(target))

    return {"count": len(names)}
