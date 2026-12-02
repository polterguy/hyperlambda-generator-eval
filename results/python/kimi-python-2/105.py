from runtime import HttpError

def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "Missing or invalid mandatory argument: name")
    return "Hello, " + name + "!"
