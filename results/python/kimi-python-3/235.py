import requests

from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    if "id" not in args:
        raise HttpError(400, "Missing mandatory argument 'id'")

    id_value = args["id"]
    if isinstance(id_value, bool) or not isinstance(id_value, int):
        raise HttpError(400, "Argument 'id' must be a long integer")

    resp = requests.delete(ECHO_URL, params={"id": id_value})

    return {"found": resp.status_code == 200}
