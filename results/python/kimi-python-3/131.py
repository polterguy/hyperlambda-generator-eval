from runtime import HttpError, path, virtual, db_path, log


def _as_integer(value, name):
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer.")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            pass
    raise HttpError(400, f"Argument '{name}' must be an integer.")


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "JSON object arguments expected.")

    if "a" not in args:
        raise HttpError(400, "Missing mandatory argument 'a'.")
    if "b" not in args:
        raise HttpError(400, "Missing mandatory argument 'b'.")

    a = _as_integer(args["a"], "a")
    b = _as_integer(args["b"], "b")

    # Iterative Euclidean algorithm: repeatedly replace the pair by the
    # divisor and the remainder until the remainder is 0, then return the
    # last non-zero divisor.
    x, y = abs(a), abs(b)
    while y != 0:
        x, y = y, x % y

    return x
