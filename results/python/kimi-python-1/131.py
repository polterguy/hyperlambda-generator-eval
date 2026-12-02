from runtime import HttpError


def _as_integer(value, name):
    if isinstance(value, bool):
        raise HttpError(400, "argument '%s' must be an integer" % name)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, "argument '%s' must be an integer" % name)
    raise HttpError(400, "argument '%s' must be an integer" % name)


def _gcd(a, b):
    a, b = abs(a), abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "expected a JSON object with arguments 'a' and 'b'")
    if "a" not in args or args["a"] is None:
        raise HttpError(400, "missing mandatory argument 'a'")
    if "b" not in args or args["b"] is None:
        raise HttpError(400, "missing mandatory argument 'b'")

    a = _as_integer(args["a"], "a")
    b = _as_integer(args["b"], "b")

    return _gcd(a, b)
