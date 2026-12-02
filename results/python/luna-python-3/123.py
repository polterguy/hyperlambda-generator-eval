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
        if value is not None and not isinstance(value, (str, int, float, bool)):
            raise HttpError(400, "values must contain only scalar values")

        # Keep booleans distinct from numbers, despite Python treating True == 1.
        key = (bool, value) if isinstance(value, bool) else (type(value), value)
        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
