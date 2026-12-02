from http.cookies import SimpleCookie

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    theme = None
    cookie_header = request.headers.get("cookie")
    if cookie_header:
        cookies = SimpleCookie()
        try:
            cookies.load(cookie_header)
        except Exception:
            cookies = SimpleCookie()
        morsel = cookies.get("theme")
        if morsel is not None:
            theme = morsel.value
    return {"theme": theme}
