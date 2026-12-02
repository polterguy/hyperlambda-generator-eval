from http.cookies import SimpleCookie


def handle(args, request, response):
    cookie_header = request.headers.get("Cookie", "")
    cookies = SimpleCookie()
    cookies.load(cookie_header)
    morsel = cookies.get("theme")
    return {"theme": morsel.value if morsel else None}
