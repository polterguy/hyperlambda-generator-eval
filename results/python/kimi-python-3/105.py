from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "name" not in args:
        raise HttpError(400, "Missing mandatory argument: name")

    name = args["name"]

    if not isinstance(name, str) or isinstance(name, bool):
        raise HttpError(400, "Argument 'name' must be a string")

    return f"Hello, {name}!"
