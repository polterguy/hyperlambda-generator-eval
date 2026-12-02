def handle(args, request, response):
    return {"tenant": request.headers.get("X-Tenant")}
