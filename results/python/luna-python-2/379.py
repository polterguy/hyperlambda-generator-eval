from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    age = args.get("age")
    if isinstance(age, bool) or not isinstance(age, int):
        raise HttpError(400, "age must be an integer")
    if age < 18:
        raise HttpError(403, "Too young")
    return {"ok": True}
