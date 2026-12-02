import requests

from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    if "id" not in args or args["id"] is None:
        raise HttpError(400, "Missing mandatory argument 'id'.")

    item_id = args["id"]
    if isinstance(item_id, bool) or not isinstance(item_id, int):
        try:
            item_id = int(item_id)
        except (TypeError, ValueError):
            raise HttpError(400, "Argument 'id' must be a long integer.")

    result = requests.delete(ECHO_URL, params={"id": item_id})

    return {"found": result.status_code == 200}
