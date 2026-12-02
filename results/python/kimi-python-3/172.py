import json

import requests

from runtime import HttpError, path


def handle(args, request, response):
    try:
        resp = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=30,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to fetch users: {exc}")

    try:
        users = resp.json()
    except ValueError:
        raise HttpError(502, "response was not valid JSON")

    if not isinstance(users, list):
        raise HttpError(502, "expected a JSON array of users")

    names = [user["name"] for user in users if isinstance(user, dict) and "name" in user]

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(names, f)

    return {"count": len(names)}
