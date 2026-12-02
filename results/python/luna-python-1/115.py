from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    number = args.get("number")
    width = args.get("width")

    if type(number) is not int:
        raise HttpError(400, "number must be an integer")
    if type(width) is not int:
        raise HttpError(400, "width must be an integer")

    return str(number).zfill(width)
