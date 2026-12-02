from runtime import HttpError, path, virtual, db_path, log
import requests


ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    # Validate the mandatory "long" argument named "id".
    if "id" not in args or args["id"] is None:
        raise HttpError(400, "Missing mandatory argument 'id'")

    id_value = args["id"]
    if isinstance(id_value, bool) or not isinstance(id_value, int):
        raise HttpError(400, "Argument 'id' must be a long integer")

    # Send the HTTP DELETE request with "id" as a query parameter.
    resp = requests.delete(ECHO_URL, params={"id": id_value})
    try:
        echoed = resp.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = echoed.get("body") or {}

    # Return the echoed HTTP verb and the echoed id from the body.
    return {
        "verb": echoed.get("verb"),
        "id": body.get("id"),
    }
