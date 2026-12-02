from runtime import HttpError


def handle(args, request, response):
    values = args.get("values")
    if not isinstance(values, list):
        raise HttpError(400, "values is required and must be a list of scalar values")

    seen = set()
    result = []
    for value in values:
        if value is not None and type(value) not in (str, bool, int, float):
            raise HttpError(400, "values must contain only scalar values")

        # JSON booleans are distinct from numbers, unlike in Python.
        key = (type(value) is bool, value)
        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
