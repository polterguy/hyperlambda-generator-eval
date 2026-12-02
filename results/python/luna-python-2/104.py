from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    number = args.get("number")
    if type(number) is not int:
        raise HttpError(400, "number must be an integer")
    return number % 2 == 0
