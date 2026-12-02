from runtime import HttpError


def handle(args, request, response):
    code = args.get("code")
    if type(code) is not int:
        raise HttpError(400, "code is required and must be an integer")

    return {200: "OK", 404: "Not Found", 500: "Server Error"}.get(code, "Unknown")
