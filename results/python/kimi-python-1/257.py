from http.cookies import SimpleCookie


def handle(args, request, response):
    cookie_header = request.headers.get("cookie", "") or ""
    cookies = SimpleCookie()
    try:
        cookies.load(cookie_header)
    except Exception:
        cookies = SimpleCookie()

    morsel = cookies.get("theme")
    return {"theme": morsel.value if morsel is not None else None}
