from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    return {"tenant": request.headers.get("X-Tenant")}
