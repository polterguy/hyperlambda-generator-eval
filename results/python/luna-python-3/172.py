import json
import os

import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        result = requests.get(
            "https://jsonplaceholder.typicode.com/users",
            timeout=20,
        )
        result.raise_for_status()
        users = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Unable to fetch users") from exc

    if not isinstance(users, list) or any(
        not isinstance(user, dict) or "name" not in user for user in users
    ):
        raise HttpError(502, "Unexpected users response")

    names = [user["name"] for user in users]
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(names, file, ensure_ascii=False)

    return {"count": len(names)}
