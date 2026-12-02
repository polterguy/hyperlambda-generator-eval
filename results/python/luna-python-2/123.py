from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "values" not in args or not isinstance(args["values"], list):
        raise HttpError(400, "values must be a list")

    result = []
    seen = set()

    for value in args["values"]:
        if value is not None and not isinstance(value, (str, bool, int, float)):
            raise HttpError(400, "values must contain only scalar values")

        # Keep booleans distinct from numbers, while treating equal integers and
        # floats as the same numeric value.
        key = ("bool", value) if isinstance(value, bool) else ("value", value)
        if key not in seen:
            seen.add(key)
            result.append(value)

    return result
