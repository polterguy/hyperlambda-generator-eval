from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        return "early"
    except Exception as exc:
        raise HttpError(500, str(exc))
    finally:
        log("info", "cleanup ran")
