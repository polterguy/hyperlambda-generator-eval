from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        return "early"
    except Exception:
        raise
    finally:
        log("info", "cleanup ran")
