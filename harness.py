#!/usr/bin/env python3
"""
Shared plumbing for the eval: finding tests, asking the model for code, deploying code as a real HTTP endpoint on the
Magic backend, invoking it with typed JSON arguments, and statically verifying its slots. Everything the judge runs on
the backend goes through the root-only endpoint in execute.post.hl.

Settings, all from environment variables:

  EVAL_BACKEND    the backend's API root, default http://localhost:5000/magic
  EVAL_USERNAME   the root user the judge logs in as, default root
  EVAL_PASSWORD   its password, default root (Magic's default)
  EVAL_TICKET     an existing root ticket (JWT), used instead of logging in
"""
import glob, json, os, re, urllib.request, urllib.error, urllib.parse

BASE = os.environ.get("EVAL_BACKEND", "http://localhost:5000/magic").rstrip("/")
# The tests name these folders in their prompts, so the repository must be cloned to exactly this path in the
# backend's files folder (README.md).
MODULE = "/modules/fine-tune-hyperlambda/generator-eval/"
EXECUTE = BASE + MODULE + "execute"
EVAL_RUN = MODULE + "deployed/"
EVAL = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(EVAL, "runs")
TESTS = os.path.join(EVAL, "tests")

class Out(str):
    """Response body that also carries its HTTP status."""
    status = 200

def _request(r, timeout):
    try:
        with urllib.request.urlopen(r, timeout=timeout) as res:
            o = Out(res.read().decode()); o.status = res.status; raw = res.getheaders()
    except urllib.error.HTTPError as e:
        o = Out(e.read().decode()); o.status = e.code; raw = e.headers.items()
    except Exception as e:
        o = Out("<<TIMEOUT>> %s" % e); o.status = 599; raw = []
    o.headers = {k.lower(): v for k, v in raw}
    o.cookies = [v for k, v in raw if k.lower() == "set-cookie"]
    return o

_token = None
def token():
    """A root ticket: EVAL_TICKET, or one from logging in with EVAL_USERNAME and EVAL_PASSWORD."""
    global _token
    if _token is None:
        _token = os.environ.get("EVAL_TICKET")
    if _token is None:
        query = urllib.parse.urlencode({"username": os.environ.get("EVAL_USERNAME", "root"),
                                        "password": os.environ.get("EVAL_PASSWORD", "root")})
        o = _request(urllib.request.Request(BASE + "/system/auth/authenticate?" + query), 60)
        if o.status != 200:
            raise SystemExit("could not log in to %s as root (HTTP %d): set EVAL_PASSWORD or EVAL_TICKET" % (BASE, o.status))
        _token = json.loads(o)["ticket"]
    return _token

def hl(code, timeout=120):
    """Executes Hyperlambda on the backend, returning its value or its nodes as JSON."""
    r = urllib.request.Request(EXECUTE, data=json.dumps({"code": code}).encode(), method="POST", headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + token()})
    o = _request(r, timeout)
    s = Out(o.strip()); s.status = o.status
    return s

def hl_str(s):
    """Hyperlambda string literal."""
    return json.dumps(s, ensure_ascii=False)

def test_file(n):
    """The file of test number n, e.g. tests/python-comparable/001-read-suppliers-sorted.hl."""
    found = glob.glob(os.path.join(TESTS, "*", "%03d-*.hl" % n))
    if len(found) != 1:
        raise SystemExit("expected one file for test %03d, found %d" % (n, len(found)))
    return found[0]

def test_set(n):
    """The folder of test number n: python-comparable, magic-only or external."""
    return os.path.basename(os.path.dirname(test_file(n)))

def prompt_of(path):
    """The leading /* */ or // comment of a test file without its comment markers, with LF line endings."""
    code = open(path, newline="").read().lstrip()
    if code.startswith("//"):
        return code.split("\n", 1)[0][2:].strip()
    m =re.search(r"/\*(.*?)\*/", code, re.S)
    lines = [re.sub(r"^\s*\* ?", "", l) for l in m.group(1).replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()

def generate(prompt):
    """Returns (code, seconds) from the model under test, or (None, error). See model.py."""
    import model
    return model.generate(prompt)

def verify_slots(code):
    """Static check: True, or the list of problems [hyperlambda.verify-slots] reports."""
    o = hl("hyperlambda.verify-slots:%s\nif\n   exists:x:@hyperlambda.verify-slots/*\n   .lambda\n      return-nodes:x:@hyperlambda.verify-slots/*\nreturn:x:@hyperlambda.verify-slots" % hl_str(code))
    if o.status != 200:
        return ["parse: %s" % o[:200]]
    return True if o.strip('"') in ("true", "True") else [o[:300]]

def deploy(path, code):
    """Saves code as an endpoint file, e.g. path='/modules/fine-tune-hyperlambda/generator-eval/deployed/x.post.hl'."""
    folder = path[:path.rindex("/") + 1]
    o = hl("if\n   not\n      io.folder.exists:%s\n   .lambda\n      io.folder.create:%s\nio.file.save:%s\n   .:%s\nreturn:ok"
           % (folder, folder, path, hl_str(code)))
    if o != "ok":
        raise RuntimeError("deploy failed: %s" % o[:200])

def call(url, verb="post", args=None, auth=True, timeout=120, headers=None):
    """Invokes an endpoint, args as query string for get/delete and JSON body otherwise. The result
    carries the HTTP status, the response headers (lowercase names) and every Set-Cookie value."""
    h = {"Authorization": "Bearer " + token()} if auth else {}
    h.update(headers or {})
    full = url if url.startswith("http") else BASE + "/" + url.lstrip("/")
    data = None
    if verb in ("get", "delete"):
        if args:
            full += ("&" if "?" in full else "?") + urllib.parse.urlencode(args)
    else:
        data = json.dumps(args or {}).encode()
        h["Content-Type"] = "application/json"
    return _request(urllib.request.Request(full, data=data, headers=h, method=verb.upper()), timeout)

def run_dir(run_id):
    d = os.path.join(RUNS, run_id)
    os.makedirs(d, exist_ok=True)
    return d

def generate_suite(run_id, numbers):
    """Generates code for every test number into runs/<run_id>/NNN.hl, skipping files already generated."""
    out = run_dir(run_id)
    meta_path = os.path.join(out, "_generation.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    for n in numbers:
        name = "%03d.hl" % n
        if os.path.exists(os.path.join(out, name)):
            continue
        code, info = generate(prompt_of(test_file(n)))
        if code is None:
            meta[name] = {"error": info}
            print("%s GENERATION FAILED %s" % (name, info))
            continue
        open(os.path.join(out, name), "w").write(code)
        meta[name] = {"seconds": info, "verify": verify_slots(code)}
        json.dump(meta, open(meta_path, "w"), indent=1)
        print("%s generated %.1fs verify=%s" % (name, info, meta[name]["verify"] is True))
    json.dump(meta, open(meta_path, "w"), indent=1)
    return out
