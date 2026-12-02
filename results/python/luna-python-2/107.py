from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    values = {}
    for name in ("part", "total"):
        if name not in args or isinstance(args[name], bool):
            raise HttpError(400, f"'{name}' must be a decimal")
        try:
            value = Decimal(str(args[name]))
        except (InvalidOperation, ValueError):
            raise HttpError(400, f"'{name}' must be a decimal")
        if not value.is_finite():
            raise HttpError(400, f"'{name}' must be a finite decimal")
        values[name] = value

    if values["total"] == 0:
        return 0

    return float(values["part"] * 100 / values["total"])
