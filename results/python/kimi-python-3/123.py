from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "values" not in args:
        raise HttpError(400, "Missing mandatory argument: values")

    values = args["values"]
    if not isinstance(values, list):
        raise HttpError(400, "Argument values must be a list")

    seen = set()
    seen_unhashable = []
    result = []
    for item in values:
        try:
            if item in seen:
                continue
            seen.add(item)
        except TypeError:
            if any(item == other for other in seen_unhashable):
                continue
            seen_unhashable.append(item)
        result.append(item)

    return result
