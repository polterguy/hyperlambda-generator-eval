from runtime import HttpError


def handle(args, request, response):
    number = args.get("number")
    width = args.get("width")

    if type(number) is not int:
        raise HttpError(400, "number must be an integer")
    if type(width) is not int:
        raise HttpError(400, "width must be an integer")

    rendered = str(number)
    if len(rendered) >= width:
        return rendered
    return rendered.rjust(width, "0")
