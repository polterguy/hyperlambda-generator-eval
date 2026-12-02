import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if "id" not in args or args["id"] is None:
        raise HttpError(400, "Missing mandatory argument 'id'")

    id_value = args["id"]
    if isinstance(id_value, bool):
        raise HttpError(400, "Argument 'id' must be a long integer")
    if not isinstance(id_value, int):
        try:
            id_value = int(id_value)
        except (TypeError, ValueError):
            raise HttpError(400, "Argument 'id' must be a long integer")

    resp = requests.delete(ECHO_URL, params={"id": id_value})
    data = resp.json()

    return {
        "verb": data.get("verb"),
        "id": (data.get("body") or {}).get("id"),
    }
