import sys
from decimal import Decimal, InvalidOperation

from runtime import HttpError


def discount_percentage(total):
    """Return the discount percentage for a given order total."""
    if total < Decimal("100"):
        return 0
    if total < Decimal("500"):
        return 5
    return 10


def handle(args, request, response):
    if "total" not in args:
        raise HttpError(400, "Missing mandatory argument: total")

    raw = args["total"]
    if isinstance(raw, bool):
        raise HttpError(400, "Argument 'total' must be a decimal number")

    try:
        total = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'total' must be a valid decimal number")

    if not total.is_finite():
        raise HttpError(400, "Argument 'total' must be a finite decimal number")

    return discount_percentage(total)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: module.py TOTAL", file=sys.stderr)
        sys.exit(2)
    try:
        amount = Decimal(sys.argv[1])
    except InvalidOperation:
        print("error: TOTAL must be a valid decimal number", file=sys.stderr)
        sys.exit(2)
    print(discount_percentage(amount))
