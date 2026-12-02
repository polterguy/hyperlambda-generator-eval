from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    a = args.get("a")
    b = args.get("b")

    if isinstance(a, bool) or not isinstance(a, int):
        raise HttpError(400, "Argument 'a' must be an integer.")
    if isinstance(b, bool) or not isinstance(b, int):
        raise HttpError(400, "Argument 'b' must be an integer.")

    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a
