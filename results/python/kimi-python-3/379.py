from runtime import HttpError


def handle(args, request, response):
    age = args.get("age")
    if age is None:
        raise HttpError(400, "Missing mandatory argument: age")
    if isinstance(age, bool) or not isinstance(age, int):
        raise HttpError(400, "Argument 'age' must be an integer")

    if age < 18:
        raise HttpError(403, "Too young")

    return {"ok": True}
