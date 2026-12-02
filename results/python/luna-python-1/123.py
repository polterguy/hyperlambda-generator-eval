from runtime import HttpError


def handle(args, request, response):
    if "values" not in args:
        raise HttpError(400, "Missing required argument: values")

    values = args["values"]
    if not isinstance(values, list):
        raise HttpError(400, "values must be a list")

    result = []
    seen = set()

    for value in values:
        if value is None:
            key = ("null",)
        elif isinstance(value, bool):
            key = ("bool", value)
        elif isinstance(value, (int, float)):
            key = ("number", value)
        elif isinstance(value, str):
            key = ("string", value)
        else:
            raise HttpError(400, "values must contain only scalar values")

        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
