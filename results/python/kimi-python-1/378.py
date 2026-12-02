from runtime import HttpError, path, virtual, db_path, log


def _parse_decimal(args, name):
    """Extract a mandatory decimal argument, failing with a 4xx on problems."""
    if name not in args or args[name] is None:
        raise HttpError(400, "Missing mandatory argument: '{}'".format(name))
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, "Argument '{}' must be a decimal number".format(name))
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            raise HttpError(400, "Argument '{}' must be a decimal number".format(name))
    raise HttpError(400, "Argument '{}' must be a decimal number".format(name))


def handle(args, request, response):
    a = _parse_decimal(args, "a")
    b = _parse_decimal(args, "b")

    outcome = {}
    try:
        outcome["result"] = a / b
    except Exception as exc:
        outcome["error"] = str(exc)
    finally:
        # Always runs after the division, whether it failed or not.
        outcome["finished"] = True

    return outcome
