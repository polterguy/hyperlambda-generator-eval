from decimal import Decimal, InvalidOperation

from runtime import HttpError


def _parse_decimal(args, name):
    """Fetch a mandatory argument and convert it to a Decimal."""
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing mandatory argument: '{name}'")
    value = args[name]
    # Booleans are technically numbers in Python but are not valid decimals here.
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be a decimal number")
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, f"Argument '{name}' must be a valid decimal number")
    if not decimal_value.is_finite():
        raise HttpError(400, f"Argument '{name}' must be a finite decimal number")
    return decimal_value


def handle(args, request, response):
    part = _parse_decimal(args, "part")
    total = _parse_decimal(args, "total")

    if total == 0:
        return 0

    return float(part * 100 / total)
