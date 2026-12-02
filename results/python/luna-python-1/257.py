from http.cookies import SimpleCookie


def handle(args, request, response):
    cookies = SimpleCookie()
    cookies.load(request.headers.get("Cookie", ""))
    cookie = cookies.get("theme")
    return cookie.value if cookie is not None else None
