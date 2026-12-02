from runtime import HttpError


def handle(args, request, response):
    name = args.get("name")
    if name is None:
        raise HttpError(400, "Missing mandatory argument: name")
    if not isinstance(name, str):
        raise HttpError(400, "Argument 'name' must be a string")
    return "Hello, " + name + "!"
