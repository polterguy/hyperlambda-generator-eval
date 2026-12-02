from runtime import HttpError, path, virtual, db_path, log

import requests

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    # Validate the mandatory "long" argument [id].
    if not isinstance(args, dict) or "id" not in args or args["id"] is None:
        raise HttpError(400, "Missing mandatory argument: id")

    item_id = args["id"]
    if isinstance(item_id, bool) or not isinstance(item_id, int):
        raise HttpError(400, "Argument 'id' must be a long integer.")

    # Issue the DELETE request with [id] as a query parameter.
    result = requests.delete(ECHO_URL, params={"id": item_id}, timeout=30)

    # 200 means the item exists, 404 means it does not; neither throws.
    if result.status_code == 200:
        return {"found": True}
    if result.status_code == 404:
        return {"found": False}

    raise HttpError(
        502,
        "Upstream endpoint returned unexpected status %d." % result.status_code,
    )
