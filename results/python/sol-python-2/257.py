from http.cookies import CookieError, SimpleCookie


def handle(args, request, response):
    cookies = SimpleCookie()
    try:
        cookies.load(request.headers.get("Cookie", ""))
    except CookieError:
        return {"theme": None}

    theme = cookies.get("theme")
    return {"theme": theme.value if theme is not None else None}
