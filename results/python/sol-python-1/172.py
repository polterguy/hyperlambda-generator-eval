import json

import requests
from runtime import HttpError, path


def handle(args, request, response):
    try:
        result = requests.get("https://jsonplaceholder.typicode.com/users", timeout=15)
        result.raise_for_status()
        users = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not fetch the users list.") from exc

    if not isinstance(users, list) or any(
        not isinstance(user, dict) or not isinstance(user.get("name"), str)
        for user in users
    ):
        raise HttpError(502, "The users endpoint returned an invalid users list.")

    names = [user["name"] for user in users]
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/usernames.json")
    with open(destination, "w", encoding="utf-8") as output:
        json.dump(names, output, ensure_ascii=False)

    return {"count": len(names)}
