from runtime import HttpError


def handle(args, request, response):
    if "age" not in args:
        raise HttpError(400, "Missing mandatory argument: age")

    age = args["age"]
    if isinstance(age, bool) or not isinstance(age, int):
        raise HttpError(400, "Invalid argument: age must be an integer")

    if age < 18:
        raise HttpError(403, "Too young")

    return {"ok": True}
