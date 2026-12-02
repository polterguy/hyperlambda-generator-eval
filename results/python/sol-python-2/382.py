import requests
from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    item_id = args.get("id")
    if type(item_id) is not int:
        raise HttpError(400, "id is required and must be an integer")

    try:
        with requests.get(
            ECHO_URL,
            params={"id": item_id},
            allow_redirects=False,
            stream=True,
            timeout=10,
        ) as upstream:
            status = upstream.status_code
    except requests.RequestException as exc:
        raise HttpError(502, "Could not reach the echo endpoint") from exc

    if 200 <= status < 300:
        return {"found": True}
    return {"found": False, "status": status}
