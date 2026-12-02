#!/usr/bin/env python3
# Shared plumbing for evaluating the Hyperlambda generator: generate code from a test file's prompt,
# deploy it as a real HTTP endpoint on the local backend, invoke it with typed JSON arguments, and
# statically verify its slots. Everything executes through the slett endpoint of this module.
import json, os, re, time, urllib.request, urllib.error, urllib.parse

BASE = "http://127.0.0.1:4444/magic"
SLETT = BASE + "/modules/fine-tune-hyperlambda/generator-eval/slett"
GENERATOR = os.environ.get("HLGEN", "/modules/fine-tune-hyperlambda/generator-eval/generate-hyperlambda.hl")
EVAL_RUN = "/modules/fine-tune-hyperlambda/generator-eval/deployed/"
EVAL = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(EVAL, "runs")

class Out(str):
    """Response body that also carries its HTTP status."""
    status = 200

def _post(url, body, headers=None, timeout=120):
    h = {"Content-Type": "application/json", "User-Agent": "magic-generator-eval/1.0"}
    h.update(headers or {})
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=timeout) as res:
            o = Out(res.read().decode()); o.status = res.status
    except urllib.error.HTTPError as e:
        o = Out(e.read().decode()); o.status = e.code
    except Exception as e:
        o = Out("<<TIMEOUT>> %s" % e); o.status = 599
    return o

def hl(code, timeout=120):
    """Executes Hyperlambda on the backend, returning its value or its nodes as JSON."""
    o = _post(SLETT, {"code": code}, timeout=timeout)
    s = Out(o.strip()); s.status = o.status
    return s

def hl_str(s):
    """Hyperlambda string literal."""
    return json.dumps(s, ensure_ascii=False)

_token = None
def token():
    global _token
    if _token is None:
        _token = hl("auth.ticket.create\n   username:root\n   roles\n      .:root\nreturn:x:@auth.ticket.create").strip('"')
    return _token

def prompt_of(path):
    """The leading /* */ or // comment of a test file without its comment markers, with LF line endings."""
    code = open(path, newline="").read().lstrip()
    if code.startswith("//"):
        return code.split("\n", 1)[0][2:].strip()
    m = re.search(r"/\*(.*?)\*/", code, re.S)
    lines = [re.sub(r"^\s*\* ?", "", l) for l in m.group(1).replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip()

def generate(prompt, retries=3):
    """Returns (code, seconds) from the local generator, or (None, error).

    The generator itself makes up to 3 attempts and throws 'Could not generate valid Hyperlambda'
    when none of them parses and verifies - that is the model's failure and is not retried here.
    Other errors (OpenAI unavailable or throttling) are retried."""
    err = ""
    for i in range(retries):
        t = time.time()
        o = hl("execute-file:%s\n   query:%s\nreturn-nodes:x:@execute-file/*" % (GENERATOR, hl_str(prompt)), timeout=300)
        if o.status == 200:
            return json.loads(o)["new_code"], round(time.time() - t, 1)
        err = "HTTP %d %s" % (o.status, o[:200])
        if "Could not generate valid Hyperlambda" in o:
            break
        time.sleep(5 * 2 ** i)
    return None, err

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
    r = urllib.request.Request(full, data=data, headers=h, method=verb.upper())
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

def run_dir(run_id):
    d = os.path.join(RUNS, run_id)
    os.makedirs(d, exist_ok=True)
    return d

def generate_suite(run_id, files):
    """Generates code for every test file into runs/<run_id>/, skipping files already generated."""
    out = run_dir(run_id)
    meta_path = os.path.join(out, "_generation.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    for f in files:
        name = os.path.basename(f)
        if os.path.exists(os.path.join(out, name)):
            continue
        # Answers generated elsewhere: keep their recorded failure, do not regenerate here.
        if os.environ.get("KEEPERR") and "error" in meta.get(name, {}):
            continue
        p = prompt_of(f)
        code, info = generate(p)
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
