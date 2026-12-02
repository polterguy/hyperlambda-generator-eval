import json
import os

import requests
from runtime import HttpError, path


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=30,
        )
        result.raise_for_status()
        users = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, f"Could not fetch users: {exc}")

    if not isinstance(users, list) or any(
        not isinstance(user, dict) or not isinstance(user.get("name"), str)
        for user in users
    ):
        raise HttpError(502, "The users response has an invalid format")

    names = [user["name"] for user in users]
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        with open(output_path, "w", encoding="utf-8") as output_file:
            json.dump(names, output_file, ensure_ascii=False)
    except OSError:
        raise HttpError(500, "Could not write usernames.json")

    return {"count": len(names)}
