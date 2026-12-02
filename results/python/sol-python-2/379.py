from runtime import HttpError


def handle(args, request, response):
    age = args.get("age")
    if type(age) is not int:
        raise HttpError(400, "age is required and must be an integer")
    if age < 18:
        raise HttpError(403, "Too young")
    return {"ok": True}
