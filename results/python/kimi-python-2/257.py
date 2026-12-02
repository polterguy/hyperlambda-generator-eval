from http.cookies import SimpleCookie

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    cookie_header = request.headers.get("cookie", "") or ""
    cookies = SimpleCookie()
    try:
        cookies.load(cookie_header)
    except Exception:
        cookies = SimpleCookie()

    value = cookies["theme"].value if "theme" in cookies else None
    return {"theme": value}
