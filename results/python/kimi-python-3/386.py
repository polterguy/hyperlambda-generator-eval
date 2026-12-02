from runtime import log


def handle(args, request, response):
    try:
        return "early"
    except Exception:
        raise
    finally:
        log("info", "cleanup ran")
