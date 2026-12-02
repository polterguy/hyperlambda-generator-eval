from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "values" not in args:
        raise HttpError(400, "Missing mandatory argument: values")

    values = args["values"]
    if not isinstance(values, list):
        raise HttpError(400, "Argument 'values' must be a list")

    for item in values:
        if item is not None and not isinstance(item, (str, int, float, bool)):
            raise HttpError(400, "Argument 'values' must contain only scalar values")

    seen = set()
    result = []
    for item in values:
        key = (type(item).__name__, item) if isinstance(item, bool) else item
        if key not in seen:
            seen.add(key)
            result.append(item)

    return result
