from runtime import HttpError


def handle(args, request, response):
    number = args.get("number")
    width = args.get("width")

    if type(number) is not int:
        raise HttpError(400, "number is required and must be an integer")
    if type(width) is not int:
        raise HttpError(400, "width is required and must be an integer")

    rendered = str(number)
    return "0" * max(0, width - len(rendered)) + rendered
