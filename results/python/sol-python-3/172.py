import json
from pathlib import Path

import requests
from runtime import HttpError, path


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://jsonplaceholder.typicode.com/users", timeout=15
        )
        upstream.raise_for_status()
        users = upstream.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the users.") from exc

    if not isinstance(users, list) or any(
        not isinstance(user, dict) or not isinstance(user.get("name"), str)
        for user in users
    ):
        raise HttpError(502, "The upstream response is not a valid user list.")

    names = [user["name"] for user in users]
    destination = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json")
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(names, ensure_ascii=False), encoding="utf-8")
    return {"count": len(names)}
