from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    values = {}

    for name in ("a", "b"):
        if name not in args or isinstance(args[name], bool):
            raise HttpError(400, f"Missing or invalid decimal argument: {name}")
        try:
            value = Decimal(str(args[name]))
            if not value.is_finite():
                raise InvalidOperation
            values[name] = value
        except (InvalidOperation, ValueError, TypeError):
            raise HttpError(400, f"Invalid decimal argument: {name}")

    result = {"finished": False}
    try:
        result["result"] = float(values["a"] / values["b"])
    except Exception as error:
        result["error"] = str(error)
    finally:
        result["finished"] = True

    return result
