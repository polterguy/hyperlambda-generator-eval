import requests

from runtime import HttpError

UPSTREAM_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if "id" not in args:
        raise HttpError(400, "missing mandatory argument: id")

    id_value = args["id"]
    if isinstance(id_value, bool) or not isinstance(id_value, int):
        raise HttpError(400, "argument 'id' must be an integer")

    try:
        upstream = requests.get(UPSTREAM_URL, params={"id": id_value}, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"upstream request failed: {exc}")

    if 200 <= upstream.status_code <= 299:
        return {"found": True}

    return {"found": False, "status": upstream.status_code}
