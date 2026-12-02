"""Runs one generated answer as if it were an endpoint invoked with HTTP POST, and prints the HTTP response as JSON.

Reads {"code": file, "args": {...}, "headers": {...}} from stdin. Executed by pyjudge.py inside sandbox-exec, which
lets it write only to the Magic files folder and temporary folders."""
import datetime
import decimal
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runtime  # noqa: E402


class Headers(dict):
    """A case-insensitive dictionary of request headers."""

    def __init__(self, d):
        super().__init__({k.lower(): v for k, v in (d or {}).items()})

    def __getitem__(self, k):
        return super().__getitem__(k.lower())

    def get(self, k, default=None):
        return super().get(k.lower(), default)

    def __contains__(self, k):
        return super().__contains__(k.lower())


class Request:
    def __init__(self, args, headers):
        self.method = "post"
        self.headers = Headers(headers)
        self.args = args


class Response:
    def __init__(self):
        self.status = 200
        self.headers = {}
        self.cookies = []

    def set_cookie(self, name, value, http_only=False, secure=False, path="/", expires=None, **_):
        c = "%s=%s; path=%s" % (name, value, path)
        if expires:
            c += "; expires=%s" % expires
        if secure:
            c += "; secure"
        if http_only:
            c += "; httponly"
        self.cookies.append(c)


def default(o):
    if isinstance(o, (datetime.date, datetime.datetime)):
        return o.isoformat()
    if isinstance(o, decimal.Decimal):
        return float(o)
    if isinstance(o, bytes):
        return o.decode("utf-8", "replace")
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def main():
    req = json.load(sys.stdin)
    response = Response()
    out = {"status": 200, "headers": {}, "cookies": [], "body": ""}
    real_stdout = sys.stdout
    sys.stdout = io.StringIO()  # print() in an answer must not break the protocol
    try:
        # The answer file ends in .hl (the judge's layout), so the loader is named explicitly.
        loader = importlib.machinery.SourceFileLoader("answer", req["code"])
        spec = importlib.util.spec_from_file_location("answer", req["code"], loader=loader)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        result = mod.handle(dict(req.get("args") or {}), Request(req.get("args") or {}, req.get("headers")), response)
        if isinstance(result, (dict, list, tuple)):
            body = json.dumps(result, default=default, ensure_ascii=False)
            response.headers.setdefault("Content-Type", "application/json")
        elif result is None:
            body = ""
        elif isinstance(result, bool):
            body = "true" if result else "false"
        elif isinstance(result, bytes):
            body = result.decode("utf-8", "replace")
        elif isinstance(result, (datetime.date, datetime.datetime)):
            body = result.isoformat()
        else:
            body = str(result)
        out.update(status=int(response.status or 200), body=body)
    except runtime.HttpError as e:
        if e.public:
            out.update(status=e.status, body=json.dumps({"message": e.message}))
        else:
            out.update(status=500 if e.status < 400 else e.status,
                       body=json.dumps({"message": "Guru meditation, come back when Universe is in order!"}))
        runtime.log("error", e.message)
    except BaseException as e:  # noqa: B902 - any crash is an HTTP 500, as in Magic
        out.update(status=500, body=json.dumps({"message": "Guru meditation, come back when Universe is in order!"}),
                   error="%s: %s" % (type(e).__name__, str(e)[:300]), trace=traceback.format_exc()[-1500:])
    out["headers"] = {k: str(v) for k, v in response.headers.items()}
    out["cookies"] = response.cookies
    out["logs"] = runtime.LOGS
    sys.stdout = real_stdout
    print(json.dumps(out, default=default))


if __name__ == "__main__":
    main()
