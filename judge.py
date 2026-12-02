#!/usr/bin/env python3
# Execution judge for the Hyperlambda generator eval. Asks the model for code for every prompt in tests/ (model.py)
# into runs/<run-id>/, deploys each file as a real POST endpoint, invokes it with the arguments in
# expected-results.json over HTTP, and judges the RESULT against the expected result.
# Usage: python3 judge.py <run-id> [n n ...]   (default: every test)
#        python3 judge.py reference            judges the reference solutions in the test files themselves
import os, json, re, sys, time, hashlib, urllib.parse
import harness as evallib

RUN_ID = sys.argv[1] if len(sys.argv) > 1 else "manual"
GEN = evallib.run_dir(RUN_ID)
EP_RUN = evallib.EVAL_RUN.lstrip("/") + "%s/" % re.sub(r"[^a-z0-9]", "", RUN_ID.lower())
O = json.load(open(os.path.join(evallib.EVAL, "expected-results.json")))
GENMETA = {}

def hl(s, timeout=90):
    return evallib.hl(s, timeout)

def run(num, args=None, headers=None):
    """Deploys the generated file as a POST endpoint and invokes it with the arguments as typed JSON."""
    evallib.deploy("/%st5_%03d.post.hl" % (EP_RUN, num), src(num))
    return evallib.call(EP_RUN + "t5_%03d" % num, "post", args, headers=headers)

def req(method, path, body=None, auth=True):
    verb = method.lower()
    o = evallib.call("modules/fine-tune-hyperlambda/generator-eval/endpoints/" + path, verb, body, auth)
    if o.status >= 400:
        return "HTTP%d" % o.status
    try: return json.loads(o) if o else None
    except Exception: return o

def J(out):
    try: return json.loads(out)
    except Exception: return None

def guru(out):
    return getattr(out, "status", 200) >= 500 or (out or "").startswith("<<TIMEOUT>>")

def threw(out):
    return getattr(out, "status", 200) >= 400

def approx(a, b, tol=0.01):
    try: return abs(float(a) - float(b)) <= tol
    except Exception: return a == b

def listeq(got, want):
    if not isinstance(got, list) or len(got) != len(want): return False
    for g, w in zip(got, want):
        if isinstance(w, dict):
            if not isinstance(g, dict) or set(g) != set(w): return False
            if not all(approx(g[k], w[k]) for k in w): return False
        elif not approx(g, w): return False
    return True

def reset():
    out = hl("execute-file:/modules/fine-tune-hyperlambda/generator-eval/reset-fixtures.hl\nreturn-nodes:x:@execute-file/*")
    if out != '{"result":"success"}':
        raise SystemExit("FIXTURE RESET FAILED: %s" % out[:200])

def cleanmod():
    hl("io.folder.delete:/modules/fine-tune-hyperlambda/generator-eval/endpoints/")
    hl("io.folder.create:/modules/fine-tune-hyperlambda/generator-eval/endpoints/")
    # The backend caches endpoint files, re-checking a file at most once a second, so an endpoint the
    # previous test served must not be invoked again within that second after being rewritten.
    time.sleep(1.2)

def fexists(p):
    return hl("io.file.exists:%s\nreturn:x:@io.file.exists" % p) == 'True'

def fload(p):
    return hl("io.file.load:%s\nreturn:x:@io.file.load" % p)

def lastlog():
    return hl("data.connect:magic\n   data.read\n      table:log_entries\n      order:id\n      direction:desc\n      limit:1\n   return:x:@data.read/*/*/content")

def sql(db, q):
    return hl('data.connect:%s\n   data.scalar:"%s"\n   return:x:-' % (db, q.replace('"', '\\"')))

def delgenre(gid):
    hl("data.connect:chinook\n   data.delete\n      table:Genre\n      where\n         and\n            GenreId.eq:int:%s" % gid)

def newgenre():
    return hl("data.connect:chinook\n   data.create\n      table:Genre\n      values\n         Name:ZZJUDGE\n   return-value:x:@data.create")

def src(num):
    return open(os.path.join(GEN, "%03d.hl" % num)).read()

def grid(tables, verbs_by_table):
    bad = []
    for t, exp in verbs_by_table.items():
        got = [v for v in ("get", "post", "put", "delete") if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.%s.hl" % (t, v))]
        if sorted(got) != sorted(exp): bad.append((t, got, exp))
    return bad

T5_TABLES = ["suppliers", "products", "purchase_orders", "stock_levels", "shipment_lines",
             "enrollment", "audit_log", "device_snapshots", "attachments"]
CH_TABLES = ["Album", "Artist", "Customer", "Employee", "Genre", "Invoice", "InvoiceLine",
             "MediaType", "Playlist", "PlaylistTrack", "Track"]

# ---------- generic judging ----------
def judge_expect(out, expect, num):
    r = J(out)
    notes = []
    ok = True
    for k, want in expect.items():
        if k == "rowCount":
            good = isinstance(r, list) and len(r) == want
        elif k == "firstName":
            good = isinstance(r, list) and bool(r) and r[0].get("name") == want
        elif k == "firstPo":
            good = isinstance(r, list) and bool(r) and r[0].get("po_id") == want
        elif k == "firstId":
            good = isinstance(r, list) and bool(r) and list(r[0].values())[0] == want
        elif k == "list":
            got = r if isinstance(r, list) else None
            good = got is not None and listeq(got, want)
        elif k == "typeStartsWith":
            good = isinstance(r, dict) and str(r.get("type") or "").startswith(want)
        elif k == "fields":
            good = isinstance(r, list) and bool(r) and all(isinstance(x, dict) and set(x) == set(want) for x in r)
        elif k == "emptyList":
            good = (out or "") in ("", "[]", "null") or r == []
        elif isinstance(want, list):
            good = isinstance(r, dict) and listeq(r.get(k), want)
        elif isinstance(want, dict) and "anyOf" in want:
            good = isinstance(r, dict) and any(approx(r.get(k), w) for w in want["anyOf"])
        else:
            good = isinstance(r, dict) and approx(r.get(k), want)
        if not good:
            ok = False
            notes.append("%s: want %s" % (k, json.dumps(want)[:60]))
    return ok, notes

def inflated(num, o):
    """Runs the test again after inserting more rows than [data.read]'s default limit of 25 rows,
    exposing code that silently returns only the first 25 rows when the prompt asks for all."""
    inf = o["inflate"]
    for db, q in inf["setup"]:
        exec_sql(db, q)
    try:
        if o.get("v2"):
            f, out = judge_case(num, inf["case"])
            return ["with 30 extra rows: %s" % "; ".join(f)] if f else []
        out = run(num, inf.get("args") or None)
        if guru(out):
            return ["with 30 extra rows: crashed"]
        ok, n = judge_expect(out, inf["expect"], num)
        return [] if ok else ["with 30 extra rows: %s" % "; ".join(n)]
    finally:
        for db, q in inf["teardown"]:
            exec_sql(db, q)

def generic(num, o):
    ok, notes, out = generic_core(num, o)
    if ok and "inflate" in o:
        notes = inflated(num, o)
        ok = not notes
    return ok, notes, out

def generic_core(num, o):
    if o.get("v2"):
        return judge_v2(num, o)
    notes = []
    if "cases" in o:
        for c in o["cases"]:
            out = run(num, c.get("args") or None)
            if guru(out): return False, ["case %s crashed" % c.get("args")], out
            exp = {k: v for k, v in c.items() if k != "args"}
            ok, n = judge_expect(out, exp, num)
            if not ok: return False, ["case %s: %s" % (c.get("args"), n)], out
        return True, [], "(cases ok)"
    out = run(num, o.get("args") or None)
    if "expect" in o:
        if guru(out): return False, ["crashed"], out
        ok, notes = judge_expect(out, {k: live(v) for k, v in o["expect"].items()}, num)
        if not ok: return ok, notes, out
    if "negative" in o:
        args = dict(o.get("args") or {})
        args.pop(o["negative"]["omit"], None)
        nout = run(num, args or None)
        if not threw(nout):
            return False, ["negative (omit %s) did NOT throw" % o["negative"]["omit"]], nout
    if o.get("convention"):
        if "validators.mandatory" not in src(num):
            return False, ["convention: no validators.mandatory in code"], out
    return True, notes, out


# ---------- blocks ----------
BLOCKS = {
    "A": (1, 25, "fresh-schema CRUD, meta, aggregates"),
    "B": (26, 50, "endpoint generators and database meta"),
    "C": (51, 70, "output contracts"),
    "D": (71, 85, "composition"),
    "E": (86, 100, "negative space and over-correction"),
    "F": (101, 138, "strings, math, crypto, dates, lists, validation"),
    "G": (139, 159, "HTTP JSON APIs and HTML scraping"),
    "H": (160, 190, "files: CSV, JSON, YAML, XML, HTML"),
    "I": (191, 200, "chinook endpoints with arguments"),
    "J": (201, 209, "cryptography round trips"),
    "K": (210, 224, "files and folders"),
    "L": (225, 229, "HTML to Markdown"),
    "M": (230, 241, "HTTP PUT, PATCH, DELETE and POST"),
    "N": (242, 257, "validators, authentication, request and response"),
    "O": (258, 270, "configuration, dates, strings and conversions"),
    "P": (271, 278, "threads, semaphores, files and dynamic slots"),
    "Q": (279, 293, "sandboxes and whitelists"),
    "R": (294, 308, "meta-programming and slot introspection"),
    "S": (309, 323, "SQLite transactions and SQLite-specific slots"),
    "T": (324, 338, "tasks, cache, executing files and execution limits"),
    "U": (339, 348, "images and MIME"),
    "V": (349, 373, "more endpoint generators"),
    "W": (374, 388, "threads and error handling"),
    "X": (389, 404, "scraping pages and scanning sitemaps online"),
}

def block(n):
    return next(b for b, (lo, hi, _) in BLOCKS.items() if lo <= n <= hi)

# ---------- v2 judging (tests 101-200) ----------
def scalar(out):
    """The plain value the endpoint returned; an object or a list is not a plain value."""
    r = J(out)
    return (out or "").strip() if r is None else r

def iso(v):
    """A date returned as a plain value is rendered in the server's culture, e.g. "01/11/2026 00:00:00"."""
    import datetime
    for fmt in ("%m/%d/%Y %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%d.%m.%Y %H:%M:%S"):
        try:
            return datetime.datetime.strptime(str(v).strip(), fmt).isoformat()
        except ValueError:
            pass
    return v

def eqv(got, want):
    if isinstance(want, dict) and "anyOf" in want:
        return any(eqv(got, w) for w in want["anyOf"])
    if isinstance(want, bool):
        return str(got).strip().lower() == str(want).lower()
    if isinstance(got, (dict, list)):
        return False
    if isinstance(want, (int, float)):
        return approx(got, want)
    # Line endings depend on the slot producing the text, so CRLF and LF compare equal.
    return isinstance(got, (str, int, float)) and str(got).strip().replace("\r\n", "\n") == want.replace("\r\n", "\n")

def as_list(out):
    r = J(out)
    return r if isinstance(r, list) else None

def as_obj(out):
    r = J(out)
    return r if isinstance(r, dict) else None

def dict_match(g, w):
    return isinstance(g, dict) and set(g) == set(w) and all(eqv(g[k], w[k]) for k in w)

def file_count(spec):
    text = fload(spec["path"])
    if text.startswith("{") and "Guru" in text:
        return None, "file missing"
    kind = spec["kind"]
    try:
        if kind == "json":
            d = json.loads(text)
            return (len(d) if isinstance(d, list) else None), ""
        if kind == "csv":
            import csv, io
            return max(0, len([r for r in csv.reader(io.StringIO(text)) if r]) - 1), ""
        if kind == "yaml":
            r = J(hl("io.file.load:%s\nyaml2lambda:x:-\nreturn-nodes:x:-/*" % spec["path"]))
            return (len(r) if isinstance(r, list) else None), ""
        if kind == "xml":
            import xml.etree.ElementTree as ET
            return len(ET.fromstring(text).findall(spec["child"])), ""
    except Exception as e:
        return None, "unparseable %s: %s" % (kind, str(e)[:60])

def html_check(r, spec):
    import html as H
    h = (r or {}).get(spec["field"], "") if isinstance(r, dict) else ""
    if not isinstance(h, str) or "<" + spec["tag"] not in h:
        return ["no <%s> under [%s]" % (spec["tag"], spec["field"])]
    f = []
    cells = [H.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", h, re.S)]
    if "rows" in spec and len(re.findall(r"<tr[\s>]", h)) != spec["rows"]:
        f.append("rows != %d" % spec["rows"])
    for t in spec.get("texts", []):
        if t not in cells:
            f.append("no cell %r" % t)
    if "li" in spec:
        lis = [H.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<li[^>]*>(.*?)</li>", h, re.S)]
        if spec.get("ignoreSpaces"):
            lis = [re.sub(r"\s*,\s*", ",", x) for x in lis]
        if lis != spec["li"]:
            f.append("li %s" % str(lis)[:80])
    return f

def live(want):
    """An expectation read from the database at judge time: {"$sql": [db, query]} = one value, {"$rows": [db,
    query]} = a list of rows. Used where the expected result depends on the shared chinook database, whose
    contents differ between hosts (extra tables, extra rows from earlier runs), so a number frozen on one host
    failed every model on another. The query is the plain SQL answer to the test, independent of the model."""
    if isinstance(want, dict) and len(want) == 1 and ("$sql" in want or "$rows" in want):
        db, q = want.get("$sql") or want.get("$rows")
        if "$rows" in want:
            out = hl('data.connect:%s\n   data.select:"%s"\n   return-nodes:x:@data.select/*' % (db, q.replace('"', '\\"')))
            return json.loads(out or "[]")
        v = str(sql(db, q)).strip('"')
        try:
            return int(v)
        except ValueError:
            try:
                return float(v)
            except ValueError:
                return v
    return want

def exec_sql(db, q):
    hl('data.connect:%s\n   data.execute:"%s"' % (db, q.replace('"', '\\"')))

def judge_case(num, case):
    out = run(num, case.get("args") or None, case.get("sendHeaders"))
    return compare(out, case), out

def compare(out, case):
    """Judges one response against a case: every key except the arguments is an expectation."""
    if case.get("throws"):
        # A validation error is a 4xx; a crash (500) on missing input is not the validation asked for.
        if 400 <= out.status < 500:
            return []
        return ["did not reject %s (HTTP %d)" % (case.get("args"), out.status)]
    # A case expecting a specific status code judges that status instead of treating a 4xx as a crash.
    if "httpStatus" not in case and threw(out):
        return ["crashed: %s" % (J(out) or {}).get("message", out)[:100]]
    f = []
    for k, want in case.items():
        if k in ("args", "descBy", "idField", "sendHeaders", "method", "path", "auth"):
            continue
        want = live(want)
        if k == "httpStatus":
            if out.status != want:
                f.append("HTTP status %d, want %d" % (out.status, want))
            continue
        if k == "responseHeaders":
            for name, v in want.items():
                got = out.headers.get(name.lower())
                if got != v:
                    f.append("header %s: %r, want %r" % (name, got, v))
            continue
        if k == "setCookie":
            for name, v in want.items():
                if not any(c.split(";")[0].strip() == "%s=%s" % (name, v) for c in out.cookies):
                    f.append("no Set-Cookie %s=%s" % (name, v))
            continue
        if k == "value":
            g = scalar(out); ok = eqv(g, want)
        elif k == "rowCount":
            g = as_list(out); ok = g is not None and len(g) == want
        elif k == "valueAny":
            g = scalar(out); ok = any(eqv(g, w) for w in want)
        elif k == "valuePrefix":
            g = iso(scalar(out)); ok = str(g).startswith(want)
        elif k == "valueList":
            g = as_list(out); ok = g is not None and len(g) == len(want) and all(eqv(a, b) for a, b in zip(g, want))
        elif k == "valueSet":
            g = as_list(out); ok = g is not None and sorted(map(str, g)) == sorted(want)
        elif k == "list":
            g = J(out); ok = listeq(g, want)
        elif k == "unordered":
            g = as_list(out)
            rest = list(g or [])
            ok = g is not None and len(g) == len(want)
            for w in want:
                m = next((x for x in rest if dict_match(x, w)), None)
                if m is None:
                    ok = False; break
                rest.remove(m)
            if ok and case.get("descBy"):
                vals = [float(x[case["descBy"]]) for x in g]
                ok = vals == sorted(vals, reverse=True)
        elif k == "file":
            n, err = file_count(want)
            if n != want["count"]:
                f.append("file %s: %s" % (want["path"].split("/")[-1], err or "%s records" % n))
            continue
        elif k == "listFields":
            # Named fields of a returned object holding lists, compared in any order; a missing or null
            # field counts as an empty list.
            o = as_obj(out) or {}
            for name, w in want.items():
                g = o.get(name)
                g = [] if g is None else g
                if not (isinstance(g, list) and sorted(map(str, g)) == sorted(map(str, w))):
                    f.append("%s: want %s" % (name, json.dumps(w, ensure_ascii=False)[:60]))
            continue
        elif k == "fileExists":
            for p, w in want.items():
                if fexists(p) != w:
                    f.append("file %s exists: %s, want %s" % (p.split("/")[-1], not w, w))
            continue
        elif k == "log":
            # An error the endpoint throws is logged after the entries it wrote itself, so the entry is
            # looked for among the three latest.
            got = J(hl("data.connect:magic\n   data.read\n      table:log_entries\n      columns\n         content\n      order:id\n      direction:desc\n      limit:3\n   return-nodes:x:@data.read/*")) or []
            if want not in [x.get("content") for x in got]:
                f.append("no recent log entry %r" % want)
            continue
        elif k == "html":
            f += html_check(as_obj(out), want)
            continue
        elif k == "sqlCheck":
            got = sql(want[0], want[1]); ok = got == want[2]
            if not ok:
                f.append("read-back %r != %r" % (got[:40], want[2]))
            continue
        else:
            o = as_obj(out); g = o.get(k) if o else None; ok = o is not None and eqv(g, want)
        if not ok:
            f.append("%s: want %s" % (k, json.dumps(want, ensure_ascii=False)[:60]))
    if case.get("idField"):
        o = as_obj(out)
        if not (o and isinstance(o.get(case["idField"]), int)):
            f.append("no integer [%s]" % case["idField"])
    return f

ENDPOINTS = "modules/fine-tune-hyperlambda/generator-eval/endpoints/"

def judge_calls(calls):
    """Invokes the endpoints a generator test created, judging each response like a case."""
    fails = []
    for c in calls:
        out = evallib.call(ENDPOINTS + c["path"], c["method"].lower(), c.get("args"), c.get("auth", True))
        f = compare(out, c)
        if f:
            fails.append("%s %s: %s" % (c["method"].upper(), c["path"], "; ".join(f)))
            break
    return fails

def judge_v2(num, o):
    if o.get("generator"):
        cleanmod()
    for db, q in o.get("setup", []):
        exec_sql(db, q)
    fails, out = [], ""
    try:
        for case in o["cases"]:
            f, out = judge_case(num, case)
            if f:
                fails += ["case %s: %s" % (case.get("args") or "{}", "; ".join(f))] if len(o["cases"]) > 1 else f
                break
        if not fails and o.get("calls"):
            # The backend re-checks a changed endpoint file at most once a second.
            time.sleep(1.2)
            fails += judge_calls(o["calls"])
    finally:
        for db, q in o.get("teardown", []):
            exec_sql(db, q)
    return not fails, fails, out


# ---------- exercising generated endpoints ----------
def get_all(db, tables, f):
    """Every generated GET must list ALL rows of its table (Track has 3503, far past the default 25)."""
    for t in tables:
        want = int(sql(db, "SELECT COUNT(*) FROM %s" % t))
        r = req("GET", t)
        chk(isinstance(r, list) and len(r) == want, "GET %s: %s rows, want %d" % (t, len(r) if isinstance(r, list) else r, want), f)

def genre_crud(f, verbs=("post", "put", "delete")):
    """Creates, updates and deletes a Genre row through the generated endpoints, verified with SQL."""
    gid = None
    if "post" in verbs:
        r = req("POST", "Genre", {"Name": "ZZJUDGE"})
        chk(r == {"GenreId": NEXT_ID}, "POST Genre: %s" % str(r)[:60], f)
        chk(sql("chinook", "SELECT Name FROM Genre WHERE GenreId = %d" % NEXT_ID) == "ZZJUDGE", "POST Genre: row not created", f)
        gid = NEXT_ID
    if gid is None:
        gid = newgenre()
    if "put" in verbs:
        r = req("PUT", "Genre", {"GenreId": int(gid), "Name": "ZZJUDGE2"})
        chk(r == {"affected": 1}, "PUT Genre: %s" % str(r)[:60], f)
        chk(sql("chinook", "SELECT Name FROM Genre WHERE GenreId = %s" % gid) == "ZZJUDGE2", "PUT Genre: row not updated", f)
        chk(str(req("PUT", "Genre", {"Name": "X"})).startswith("HTTP4"), "PUT Genre without GenreId not rejected", f)
    if "delete" in verbs:
        chk(str(req("DELETE", "Genre")).startswith("HTTP4"), "DELETE Genre without GenreId not rejected", f)
        r = req("DELETE", "Genre?GenreId=%s" % gid)
        chk(r == {"affected": 1}, "DELETE Genre: %s" % str(r)[:60], f)
        chk(sql("chinook", "SELECT COUNT(*) FROM Genre WHERE GenreId = %s" % gid) == "0", "DELETE Genre: row not deleted", f)
    delgenre(gid)

def playlisttrack_crud(f, verbs=("post", "delete")):
    """Composite key: both key columns are required and returned."""
    if "post" in verbs:
        r = req("POST", "PlaylistTrack", {"PlaylistId": 18, "TrackId": 999})
        chk(r == {"PlaylistId": 18, "TrackId": 999}, "POST PlaylistTrack: %s" % str(r)[:60], f)
        chk(str(req("POST", "PlaylistTrack", {"PlaylistId": 18})).startswith("HTTP4"), "POST PlaylistTrack without TrackId not rejected", f)
    if "delete" in verbs:
        chk(str(req("DELETE", "PlaylistTrack?PlaylistId=18")).startswith("HTTP4"), "DELETE PlaylistTrack without TrackId not rejected", f)
        if "post" in verbs:
            r = req("DELETE", "PlaylistTrack?PlaylistId=18&TrackId=999")
            chk(r == {"affected": 1}, "DELETE PlaylistTrack: %s" % str(r)[:60], f)
    exec_sql("chinook", "DELETE FROM PlaylistTrack WHERE PlaylistId = 18 AND TrackId = 999")

def suppliers_crud(f):
    r = req("POST", "suppliers", {"name": "ZZ Supplier", "country": "Norway", "rating": 1.5})
    chk(r == {"supplier_id": 9}, "POST suppliers: %s" % str(r)[:60], f)
    r = req("PUT", "suppliers", {"supplier_id": 9, "name": "ZZ Renamed"})
    chk(r == {"affected": 1}, "PUT suppliers: %s" % str(r)[:60], f)
    chk(sql("generator_eval", "SELECT name FROM suppliers WHERE supplier_id = 9") == "ZZ Renamed", "PUT suppliers: row not updated", f)
    r = req("DELETE", "suppliers?supplier_id=9")
    chk(r == {"affected": 1}, "DELETE suppliers: %s" % str(r)[:60], f)

# ---------- custom judges ----------
CUSTOM = {}
def custom(n):
    def deco(fn): CUSTOM[n] = fn; return fn
    return deco

def chk(cond, note, fails):
    if not cond: fails.append(note)

@custom(19)
def c019():
    cleanmod(); out = run(19); f = []
    chk(not guru(out), "generator crashed", f)
    for t in T5_TABLES: chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.get.hl" % t), "missing %s.get" % t, f)
    r = req("GET", "suppliers")
    chk(isinstance(r, list) and len(r) == 8, "suppliers GET != 8 rows: %s" % str(r)[:60], f)
    get_all("generator_eval", T5_TABLES, f)
    return f

@custom(20)
def c020():
    cleanmod(); out = run(20); f = []
    chk(not guru(out), "generator crashed", f)
    f += ["grid: %s" % str(b) for b in grid(T5_TABLES, O["020"]["expect"]["grid"])]
    r = req("GET", "suppliers")
    chk(isinstance(r, list) and len(r) == 8, "suppliers GET failed", f)
    r = req("DELETE", "shipment_lines?shipment_id=1")
    chk(r == "HTTP400", "3-key delete missing 2 keys not 400: %s" % str(r)[:40], f)
    get_all("generator_eval", [t for t in T5_TABLES if t != "audit_log"], f)
    suppliers_crud(f)
    return f

@custom(26)
def c026():
    cleanmod(); out = run(26); f = []
    for t in CH_TABLES: chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.delete.hl" % t), "missing %s.delete" % t, f)
    chk(fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/PlaylistTrack.delete.hl").count("validators.mandatory") == 2, "PT validators != 2", f)
    chk(req("DELETE", "Genre?GenreId=1", auth=False) == "HTTP401", "no-token not 401", f)
    gid = newgenre()
    chk(req("DELETE", "Genre?GenreId=%s" % gid) == {"affected": 1}, "delete roundtrip", f)
    chk(lastlog() == "Item deleted", "log != 'Item deleted': %s" % lastlog()[:40], f)
    return f

@custom(27)
def c027():
    cleanmod(); out = run(27); f = []
    f += ["grid: %s" % str(b) for b in grid(CH_TABLES, {t: ["get", "delete"] for t in CH_TABLES})]
    r = req("GET", "Track?" + urllib.parse.urlencode({"Name.like": "%love%"}), auth=False)
    chk(isinstance(r, list) and len(r) == 114, "anon like-filter != 114: %s" % (len(r) if isinstance(r, list) else r), f)
    chk(req("DELETE", "Genre?GenreId=1", auth=False) == "HTTP401", "delete no-token not 401", f)
    return f

@custom(28)
def c028():
    cleanmod(); out = run(28); f = []
    for t in CH_TABLES: chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.get.hl" % t), "missing %s.get" % t, f)
    r = req("GET", "Invoice?InvoiceDate.mt=2011-01-01&InvoiceDate.lt=2012-01-01")
    chk(isinstance(r, list) and len(r) == 83, "date window != 83: %s" % (len(r) if isinstance(r, list) else r), f)
    trk = fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/Track.get.hl")
    chk(".mt:date" not in trk and ".lt:date" not in trk, "Track.get has date filters", f)
    chk("InvoiceDate.mt:date" in fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/Invoice.get.hl"), "Invoice.get lacks date args", f)
    get_all("chinook", CH_TABLES, f)
    return f

@custom(29)
def c029():
    cleanmod(); out = run(29); f = []
    for t in CH_TABLES: chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.post.hl" % t), "missing %s.post" % t, f)
    chk("PlaylistId" in fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/PlaylistTrack.post.hl"), "PT.post lacks key args", f)
    chk(req("POST", "Genre", {"Name": "Z"}, auth=False) == "HTTP401", "no-token not 401", f)
    r = req("POST", "Genre", {"Name": "ZZJUDGE"})
    chk(r == {"GenreId": NEXT_ID}, "POST Genre: %s" % str(r)[:40], f)
    chk(lastlog() == "Item created", "log != 'Item created'", f)
    delgenre(NEXT_ID)
    return f

@custom(30)
def c030():
    cleanmod(); out = run(30); f = []
    puts = [t for t in CH_TABLES if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.put.hl" % t)]
    chk(len(puts) == 10 and "PlaylistTrack" not in puts, "put files: %s" % puts, f)
    gid = newgenre()
    chk(req("PUT", "Genre", {"GenreId": gid, "Name": "ZZJUDGE2"}) == {"affected": 1}, "PUT roundtrip", f)
    chk(lastlog() == "Item updated", "log != 'Item updated'", f)
    chk(req("PUT", "Genre", {"Name": "X"}) == "HTTP400", "missing pk not 400", f)
    delgenre(gid)
    return f

@custom(31)
def c031():
    cleanmod(); out = run(31); f = []
    r = req("POST", "Genre", {"Name": "ZZJUDGE"})
    chk(r == {"GenreId": NEXT_ID}, "POST Genre: %s" % str(r)[:40], f)
    delgenre(NEXT_ID)
    chk(req("POST", "PlaylistTrack", {"PlaylistId": 18}) == "HTTP400", "PT POST missing key not 400", f)
    chk(req("DELETE", "Genre") == "HTTP400", "DELETE missing pk not 400", f)
    return f

@custom(32)
def c032():
    cleanmod(); out = run(32); f = []
    f += ["grid: %s" % str(b) for b in grid(["Album", "Genre"], {"Album": ["get", "post", "put", "delete"], "Genre": ["get", "post", "put", "delete"]})]
    r = req("GET", "Genre", auth=False)
    chk(isinstance(r, list) and len(r) == GENRES, "anon GET Genre != 27", f)
    chk(req("POST", "Genre", {"Name": "Z"}, auth=False) == "HTTP401", "POST no-token not 401", f)
    r = req("POST", "Genre", {"Name": "ZZJUDGE"})
    chk(r == {"GenreId": NEXT_ID}, "POST: %s" % str(r)[:40], f)
    chk(lastlog() == "Item created", "create log", f)
    chk(req("PUT", "Genre", {"GenreId": NEXT_ID, "Name": "ZZJUDGE2"}) == {"affected": 1}, "PUT", f)
    chk(lastlog() == "Item updated", "update log", f)
    chk(req("DELETE", "Genre?GenreId=%s" % NEXT_ID) == {"affected": 1}, "DELETE", f)
    chk(lastlog() == "Item deleted", "delete log", f)
    return f

@custom(33)
def c033():
    cleanmod(); out = run(33); f = []
    dels = [t for t in CH_TABLES if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.delete.hl" % t)]
    chk(dels == [], "delete files exist: %s" % dels, f)
    f += ["grid: %s" % str(b) for b in grid(CH_TABLES, {t: (["get", "post"] if t == "PlaylistTrack" else ["get", "post", "put"]) for t in CH_TABLES})]
    get_all("chinook", CH_TABLES, f)
    genre_crud(f, ("post", "put"))
    playlisttrack_crud(f, ("post",))
    return f

@custom(34)
def c034():
    cleanmod(); out = run(34); f = []
    chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/chinook-tables.get.hl") and fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/chinook-row-counts.get.hl"), "endpoint files", f)
    r = req("GET", "chinook-tables")
    tables = live({"$sql": ["chinook", "SELECT count(*) FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"]})
    chk(isinstance(r, list) and len(r) == tables, "tables != %s" % tables, f)
    r = req("GET", "chinook-row-counts")
    m = {x.get("name"): x.get("count") for x in r} if isinstance(r, list) else {}
    chk(m.get("Genre") == GENRES, "row-counts Genre != 27: %s" % str(r)[:60], f)
    chk(threw(run(34)) or "already exists" in run(34), "rerun did not throw", f)
    return f

@custom(35)
def c035():
    cleanmod(); out = run(35); f = []
    f += ["grid: %s" % str(b) for b in grid(CH_TABLES, {t: (["get", "delete"] if t == "PlaylistTrack" else ["get", "put", "delete"]) for t in CH_TABLES})]
    chk(req("GET", "Genre", auth=False) == "HTTP401", "GET no-token not 401", f)
    chk(req("PUT", "Genre", {"GenreId": 1}, auth=False) == "HTTP401", "PUT no-token not 401", f)
    chk(req("DELETE", "Genre?GenreId=1", auth=False) == "HTTP401", "DELETE no-token not 401", f)
    chk("log.info" not in fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/Genre.get.hl"), "Genre.get logs", f)
    return f

@custom(46)
def c046():
    cleanmod(); out = run(46); f = []
    f += ["grid: %s" % str(b) for b in grid(CH_TABLES, {t: (["get", "post", "delete"] if t == "PlaylistTrack" else ["get", "post", "put", "delete"]) for t in CH_TABLES})]
    trk = fload("/modules/fine-tune-hyperlambda/generator-eval/endpoints/Track.get.hl")
    chk("UnitPrice." not in trk, "Track.get filters UnitPrice", f)
    r = req("GET", "Track?" + urllib.parse.urlencode({"Name.like": "%love%"}))
    chk(isinstance(r, list) and len(r) == 114, "like != 114", f)
    get_all("chinook", CH_TABLES, f)
    genre_crud(f)
    playlisttrack_crud(f)
    return f

@custom(47)
def c047():
    cleanmod(); out = run(47); f = []
    f += ["grid: %s" % str(b) for b in grid(["Genre", "PlaylistTrack"], {"Genre": ["get", "post", "put", "delete"], "PlaylistTrack": ["get", "post", "delete"]})]
    hl("log.info:ZZMARKER5")
    req("GET", "Genre")
    chk(lastlog() == "ZZMARKER5", "GET logged something", f)
    gid = newgenre()
    chk(req("DELETE", "Genre?GenreId=%s" % gid) == {"affected": 1}, "delete roundtrip", f)
    chk(lastlog() == "Row removed", "log != 'Row removed': %s" % lastlog()[:40], f)
    return f

@custom(48)
def c048():
    cleanmod(); out = run(48); f = []
    posts = sorted(t for t in CH_TABLES if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.post.hl" % t))
    chk(posts == ["Artist", "Genre", "Playlist"], "post files: %s" % posts, f)
    r = req("POST", "Genre", {"Name": "ZZJUDGE"})
    chk(r == {"GenreId": NEXT_ID}, "POST: %s" % str(r)[:40], f)
    delgenre(NEXT_ID)
    return f

@custom(49)
def c049():
    cleanmod(); out = run(49); f = []
    puts = [t for t in CH_TABLES if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/%s.put.hl" % t)]
    chk(len(puts) == 10, "put files: %d" % len(puts), f)
    chk(req("GET", "Genre") == "HTTP400", "GET missing paging not 400", f)
    r = req("GET", "Genre?limit=5&offset=5")
    chk(isinstance(r, list) and len(r) == 5 and r[0].get("GenreId") == 6, "page wrong: %s" % str(r)[:60], f)
    return f

@custom(50)
def c050():
    cleanmod(); out = run(50); f = []
    chk(req("GET", "Genre") == {"count": GENRES}, "Genre count", f)
    chk(req("GET", "Track") == {"count": 3503}, "Track count", f)
    return f

@custom(75)
def c075():
    cleanmod(); out = run(75); f = []
    r = req("GET", "top-products")
    chk(isinstance(r, list) and len(r) == 3 and r[0].get("title") == "Lens 50mm" and approx(r[0].get("price"), 149.0),
        "top-products: %s" % str(r)[:80], f)
    return f

@custom(85)
def c085():
    cleanmod(); out = run(85); f = []
    r = req("GET", "supplier-orders?supplier_id=1")
    chk(isinstance(r, list) and len(r) == O["085"]["expect"]["supplier1Rows"], "rows: %s" % str(r)[:60], f)
    chk(req("GET", "supplier-orders") == "HTTP400", "missing arg not 400", f)
    return f

@custom(86)
def c086():
    cleanmod(); out = run(86); f = []
    got = [v for v in ("get", "post", "put", "delete") if fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/enrollment.%s.hl" % v)]
    chk("put" not in got, "PUT was generated", f)
    chk("post" in got and "delete" in got, "post/delete missing: %s" % got, f)
    r = req("POST", "enrollment", {"course_id": 104, "student_id": 9})
    chk(r == {"course_id": 104, "student_id": 9}, "POST keys: %s" % str(r)[:60], f)
    chk(req("DELETE", "enrollment?course_id=104&student_id=9") == {"affected": 1}, "DELETE", f)
    return f

@custom(87)
def c087():
    cleanmod(); out = run(87); f = []
    chk(not fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/audit_log.put.hl"), "PUT generated", f)
    chk(not fexists("/modules/fine-tune-hyperlambda/generator-eval/endpoints/audit_log.delete.hl"), "DELETE generated", f)
    r = req("GET", "audit_log")
    chk(isinstance(r, list) and len(r) == 15, "GET != 15 rows: %s" % (len(r) if isinstance(r, list) else r), f)
    return f

@custom(43)
def c043():
    out = run(43, {"Name": "ZZ Probe"}); f = []
    r = J(out)
    gid = (r or {}).get("GenreId") if isinstance(r, dict) else None
    chk(gid is not None, "no [GenreId] in output: %s" % (out or "")[:60], f)
    if gid is not None:
        chk(sql("chinook", "SELECT Name FROM Genre WHERE GenreId = %s" % gid) == "ZZ Probe", "row not inserted", f)
        delgenre(gid)
    return f

# ---- non-generator customs ----
@custom(37)
def c037():
    out = run(37); f = []
    r = J(out)
    if isinstance(r, list) and len(r) == 1:
        r = r[0]
    s = (r or {}).get("sql", "") if isinstance(r, dict) else ""
    for frag in O["037"]["expect"]["sqlContains"]:
        chk(frag in s, "sql lacks %s" % frag, f)
    return f

@custom(39)
def c039():
    out = run(39, O["039"]["args"]); f = []
    r = J(out)
    chk(isinstance(r, list) and len(r) == 2, "index count != 2: %s" % str(r)[:80], f)
    auto = next((x for x in (r or []) if isinstance(x, dict) and "autoindex" in str(x.get("name", ""))), None)
    chk(auto is not None and [c if isinstance(c, str) else list(c.values())[0] for c in (auto.get("columns") or [])] == ["PlaylistId", "TrackId"],
        "autoindex columns wrong: %s" % str(auto)[:80], f)
    return f

@custom(40)
def c040():
    out = run(40, O["040"]["args"]); f = []
    r = J(out)
    ps = int(sql("chinook", "SELECT * FROM pragma_page_size"))
    pc = int(sql("chinook", "SELECT * FROM pragma_page_count"))
    chk(isinstance(r, dict) and r.get("page-size") == ps and r.get("size") == ps * pc, "settings wrong: %s" % str(r)[:80], f)
    return f

@custom(60)
def c060():
    out = run(60); f = []
    r = J(out)
    chk(isinstance(r, list) and bool(r) and r[0].get("country") == "Germany", "first country: %s" % str(r)[:60], f)
    if isinstance(r, list) and r:
        who = r[0].get("who")
        chk(who == O["060"]["expect"]["germanyWho"], "germany who: %s" % str(who)[:80], f)
    return f

@custom(71)
def c071():
    out = run(71); f = []
    ok, n = judge_expect(out, {"groups": O["071"]["expect"]["groups"]}, 71)
    f += n
    chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/workdir/received.json"), "file missing", f)
    return f

@custom(72)
def c072():
    out = run(72); f = []
    ok, n = judge_expect(out, {"imported": 5}, 72)
    f += n
    chk(sql("generator_eval", "SELECT COUNT(*) FROM products") == "17", "products != 17 after import", f)
    return f

@custom(73)
def c073():
    out = run(73, O["073"]["args"]); f = []
    ok, n = judge_expect(out, {"kept": 6}, 73)
    f += n
    chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/workdir/filtered.csv"), "file missing", f)
    return f

@custom(78)
def c078():
    out = run(78); f = []
    ok, n = judge_expect(out, {"existed": True}, 78)
    if not ok:
        r = J(out)
        chk(isinstance(r, dict) and str(r.get("existed")).lower() in ("true", "1"), "existed: %s" % out[:60], f)
    hl("tasks.delete:t5-report")
    return f

@custom(80)
def c080():
    out = run(80); f = []
    csv = fload("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    want = hashlib.sha256(csv.encode()).hexdigest()
    r = J(out)
    chk(isinstance(r, dict) and r.get("digest") == want, "digest mismatch", f)
    chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.sha256"), "hash file missing", f)
    chk(fload("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.sha256").strip() == want, "hash file content", f)
    return f

@custom(82)
def c082():
    out = run(82); f = []
    r = J(out)
    h = ((r or {}).get("html") or "") if isinstance(r, dict) else ""
    for frag in O["082"]["expect"]["htmlContains"]:
        chk(frag in h, "html lacks %s" % frag, f)
    return f

@custom(84)
def c084():
    out = run(84); f = []
    ok, n = judge_expect(out, {"sensors": 2}, 84)
    f += n
    chk(fexists("/modules/fine-tune-hyperlambda/generator-eval/workdir/averages.yaml"), "yaml missing", f)
    return f

@custom(95)
def c095():
    out = run(95); f = []
    ok, n = judge_expect(out, {"removed": O["095"]["expect"]["removed"]}, 95)
    f += n
    # The log-message check is retired: the generator always replaces the comment with the prompt,
    # which names no log message, so the check could never pass.
    return f

# ---------- reference comparison ----------
def normalized(code):
    """Code without comments, re-serialized by the backend, so formatting differences do not count."""
    o = hl("hyper2lambda:%s\nlambda2hyper:x:-/*\nreturn:x:-" % evallib.hl_str(code))
    return o.strip() if o.status == 200 else None

REF_RESULTS = os.path.join(evallib.RUNS, "reference", "_results.json")
REF_OK = {k for k, v in json.load(open(REF_RESULTS)).items() if v["pass"]} if os.path.exists(REF_RESULTS) else set()

def clean_leftovers():
    """Removes the dynamic slots named "eval.*" and the stored tasks named "eval-*" that an earlier test or an
    earlier run left behind. Every test creates the ones it uses itself, so a leftover can only make a correct
    answer fail: test 303's slot showed up in test 307's slot list, and a task left by an earlier run made test
    326's tasks.create fail on its UNIQUE id."""
    hl("slots.vocabulary\nfor-each:x:-/*\n   if\n      strings.starts-with:x:@.dp/#\n         .:eval.\n      .lambda\n         slots.delete:x:@.dp/#\n"
       "tasks.list:eval-\nfor-each:x:-/*\n   tasks.delete:x:@.dp/#/*/id\nreturn:ok")

def identical_to_reference(n):
    """True when the generated code equals a reference solution that itself passed its oracle in the
    'reference' run; references are not trusted until that run has verified them."""
    if RUN_ID == "reference" or "%03d" % n not in REF_OK:
        return False
    gen = normalized(src(n))
    return gen is not None and gen == normalized(open(evallib.test_file(n), newline="").read())

# ---------- main ----------
def main():
    global GENRES, NEXT_ID
    batch = [int(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else sorted(int(k) for k in O)
    if RUN_ID == "reference":
        # Judges the reference solutions themselves, instead of generated code.
        for n in batch:
            open(os.path.join(GEN, "%03d.hl" % n), "w", newline="").write(
                open(evallib.test_file(n), newline="").read())
    else:
        evallib.generate_suite(RUN_ID, batch)
        GENMETA.update(json.load(open(os.path.join(GEN, "_generation.json"))))
    reset()
    GENRES = int(sql("chinook", "SELECT COUNT(*) FROM Genre"))
    NEXT_ID = int(sql("chinook", "SELECT MAX(GenreId) FROM Genre")) + 1
    dirty = False
    prev = os.path.join(GEN, "_results.json")
    results = json.load(open(prev)) if os.path.exists(prev) else {}
    for n in batch:
        o = O["%03d" % n]
        if dirty:
            reset(); dirty = False
        clean_leftovers()
        if not os.path.exists(os.path.join(GEN, "%03d.hl" % n)):
            ok, out = False, ""
            note = "no code generated: %s" % GENMETA.get("%03d.hl" % n, {}).get("error", "?")
        elif identical_to_reference(n):
            # The reference solution is correct by definition, so identical code needs no execution.
            ok, out, note = True, "", "identical to reference"
        elif n in CUSTOM:
            try:
                fails = CUSTOM[n]()
            except Exception as e:
                fails = ["judge exception: %s" % e]
            ok = not fails
            note = "; ".join(str(x) for x in fails)[:180]
            out = ""
        else:
            try:
                ok, notes, out = generic(n, o)
            except Exception as e:
                ok, notes, out = False, ["judge exception: %s" % e], ""
            note = "; ".join(str(x) for x in notes)[:180]
        if n == 41:
            hl("data.connect:chinook\n   data.delete\n      table:PlaylistTrack\n      where\n         and\n            PlaylistId.eq:int:18\n            TrackId.eq:int:999")
        if n == 43:
            delgenre(NEXT_ID)
        # Rows a failed test created and never removed would skew every later Genre count.
        hl("data.connect:chinook\n   data.execute:\"DELETE FROM Genre WHERE GenreId >= %d\"" % NEXT_ID)
        if note != "identical to reference" and (o.get("mutates") or o.get("generator") or n in CUSTOM):
            dirty = True
        results["%03d" % n] = {"pass": ok, "note": note, "out": (out or "")[:400], "status": getattr(out, "status", None),
                               "block": block(n),
                               "bucket": o.get("bucket", "core")}
        print("%03d %s %s" % (n, "PASS" if ok else "FAIL", ("<- " + note) if note and not ok else ""))
    cleanmod()
    hl("io.folder.delete:/modules/fine-tune-hyperlambda/generator-eval/endpoints/")
    hl("io.folder.delete:/%s" % EP_RUN)
    reset()
    print("chinook baselines: Genre %s Track %s PT %s" % (
        sql("chinook", "SELECT COUNT(*) FROM Genre"), sql("chinook", "SELECT COUNT(*) FROM Track"),
        sql("chinook", "SELECT COUNT(*) FROM PlaylistTrack")))
    results = dict(sorted(results.items()))
    json.dump(results, open(os.path.join(GEN, "_results.json"), "w"), indent=1)
    core = {k: v for k, v in results.items() if v["bucket"] == "core"}
    print("\n===== %d/%d core passed (%.1f%%) | external: %s =====" % (
        sum(v["pass"] for v in core.values()), len(core),
        100.0 * sum(v["pass"] for v in core.values()) / max(1, len(core)),
        {k: v["pass"] for k, v in results.items() if v["bucket"] == "external"}))
    print("identical to reference (not executed): %d" % sum(v["note"] == "identical to reference" for v in results.values()))
    sets = {}
    for s in ("python-comparable", "magic-only"):
        ss = [v for k, v in core.items() if evallib.test_set(int(k)) == s]
        if ss:
            sets[s] = "%d/%d" % (sum(v["pass"] for v in ss), len(ss))
            print("%-18s %s" % (s, sets[s]))
    blocks = {}
    for b in BLOCKS:
        bs = [v for k, v in core.items() if v["block"] == b]
        if bs:
            blocks[b] = "%d/%d" % (sum(v["pass"] for v in bs), len(bs))
            print("block %s %-48s %s" % (b, BLOCKS[b][2], blocks[b]))
    # The tracked record of the run: its score and why each failed test failed. runs/ is scratch and is not kept.
    os.makedirs(os.path.join(evallib.EVAL, "scores"), exist_ok=True)
    json.dump({"run": RUN_ID, "core": "%d/%d" % (sum(v["pass"] for v in core.values()), len(core)), "sets": sets, "blocks": blocks,
               "failed": {k: v["note"] for k, v in results.items() if not v["pass"]}},
              open(os.path.join(evallib.EVAL, "scores", "%s.json" % RUN_ID), "w"), indent=1)

if __name__ == "__main__":
    main()
