from http.cookies import SimpleCookie


def handle(args, request, response):
    cookie_header = request.headers.get("Cookie", "")
    cookies = SimpleCookie()
    cookies.load(cookie_header)
    return {"theme": cookies["theme"].value if "theme" in cookies else None}
