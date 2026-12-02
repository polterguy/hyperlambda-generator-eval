from runtime import HttpError


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "name is required and must be a string")
    return "Hello, " + name + "!"
