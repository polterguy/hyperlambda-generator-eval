import requests


def handle(args, request, response):
    result = requests.post(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json={"user": {"name": "Ada", "roles": ["admin", "developer"]}},
        timeout=10,
    )
    result.raise_for_status()
    return result.json()["body"]["user"]["roles"][1]
