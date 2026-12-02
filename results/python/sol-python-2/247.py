from runtime import HttpError


def handle(args, request, response):
    result = {}
    for name, default in (("page", 1), ("size", 25)):
        value = args.get(name, default)
        if type(value) is not int:
            raise HttpError(400, f"{name} must be an integer")
        result[name] = value
    return result
