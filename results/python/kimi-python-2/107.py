from runtime import HttpError


def _parse_decimal(name, args):
    if name not in args or args[name] is None:
        raise HttpError(400, f"missing mandatory argument: {name}")
    try:
        return float(args[name])
    except (TypeError, ValueError):
        raise HttpError(400, f"argument '{name}' must be a decimal number")


def handle(args, request, response):
    part = _parse_decimal("part", args)
    total = _parse_decimal("total", args)

    if total == 0:
        return 0

    return part * 100 / total
