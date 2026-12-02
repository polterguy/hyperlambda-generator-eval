from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "values" not in args:
        raise HttpError(400, "Missing mandatory argument: values")

    values = args["values"]
    if not isinstance(values, list):
        raise HttpError(400, "Argument 'values' must be a list of scalar values")

    result = []
    seen = set()
    for item in values:
        try:
            # Key on (type, value) so that, e.g., True and 1 stay distinct,
            # matching JSON semantics.
            key = (type(item), item)
            if key in seen:
                continue
            seen.add(key)
            result.append(item)
        except TypeError:
            # Fallback for unhashable items: linear scan with equality.
            if not any(type(item) is type(existing) and item == existing
                       for existing in result):
                result.append(item)

    return result
