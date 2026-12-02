from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    return request.method
