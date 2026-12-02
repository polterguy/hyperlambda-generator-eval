from runtime import HttpError


def handle(args, request, response):
    values = args.get("values")
    if not isinstance(values, list):
        raise HttpError(400, "values must be a list of JSON scalar values")

    seen = set()
    result = []
    for value in values:
        kind = type(value)
        if kind not in (str, int, float, bool, type(None)):
            raise HttpError(400, "values must contain only JSON scalar values")

        # Compare numbers by value, without treating booleans as numbers.
        key = (int if kind is float else kind, value)
        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
