from runtime import HttpError


def handle(args, request, response):
    id_value = args.get("id")
    if not isinstance(id_value, str) or not id_value:
        raise HttpError(400, "Missing or invalid mandatory argument: id")

    response.headers["X-Report-Id"] = id_value
    return {"ok": True}
