from runtime import HttpError


def handle(args, request, response):
    values = args.get("values")
    if not isinstance(values, list):
        raise HttpError(400, "values is required and must be an array.")

    seen = set()
    result = []
    for value in values:
        if value is not None and type(value) not in (bool, int, float, str):
            raise HttpError(400, "values must contain only scalar JSON values.")

        # JSON booleans are distinct from numbers, even though True == 1 in Python.
        key = (type(value) is bool, value)
        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
