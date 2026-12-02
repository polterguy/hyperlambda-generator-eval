from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        return "early"
    except Exception:
        return "early"
    finally:
        log("info", "cleanup ran")
