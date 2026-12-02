from runtime import HttpError


def handle(args, request, response):
    # Validate the two mandatory decimal arguments.
    missing = [name for name in ("a", "b") if name not in args]
    if missing:
        raise HttpError(400, f"missing mandatory argument(s): {', '.join(missing)}")
    try:
        a = float(args["a"])
        b = float(args["b"])
    except (TypeError, ValueError):
        raise HttpError(400, "arguments 'a' and 'b' must be decimal numbers")

    out = {}
    try:
        out["result"] = a / b
    except Exception as exc:
        out["error"] = str(exc)
    finally:
        # Always runs, whether the division succeeded or failed.
        out["finished"] = True
    return out
