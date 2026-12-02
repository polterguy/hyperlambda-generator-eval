from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    def get_int(name, default):
        if name not in args:
            return default

        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"{name} must be an integer")

        if isinstance(value, int):
            return value

        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                pass

        raise HttpError(400, f"{name} must be an integer")

    return {
        "page": get_int("page", 1),
        "size": get_int("size", 25),
    }
