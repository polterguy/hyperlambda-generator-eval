from runtime import HttpError, log


def handle(args, request, response):
    try:
        return "early"
    except Exception as exc:
        raise HttpError(500, "Unexpected error") from exc
    finally:
        log("info", "cleanup ran")
