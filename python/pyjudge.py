#!/usr/bin/env python3
"""
Judges Python answers with this repository's own judge.

    python3 python/pyjudge.py <run-id> [test numbers]
    python3 python/pyjudge.py <run-id> --answers results/python/<run-id>   (judge saved answers again)

The answers are runs/<run-id>/NNN.hl (written by python/generate.py; the .hl name only keeps the judge's layout).
With --answers, the NNN.py files in that folder are copied there first. Every place where judge.py would deploy a
Hyperlambda endpoint and call it, the Python answer runs instead through python/runner.py, with the same arguments
and headers, and the judge gets the same kind of HTTP response back. Every check is the judge's own: responses,
status codes, headers, cookies, files, databases and log entries, against the same expected-results.json. Only the
tests in tests/python-comparable/ run, unless test numbers are given.

Two things differ from judging Hyperlambda:
  - The one "convention" check, which looks for the Hyperlambda slot validators.mandatory in the code, is dropped.
    That test's cases still run.
  - An answer identical to the reference solution is not passed without running, since no Python answer can be.

Each call runs in a fresh process with a 120 second timeout. On macOS it runs under sandbox-exec with
python/sandbox.sb: it may read anything and use the network (the tests call the backend and public test sites), but
may only write to Magic's files folder and temporary folders. On other systems there is no sandbox, so run it on a
machine you can throw away. Log entries the answer writes go into Magic's own log, where the judge looks for them.

Settings: the judge's own (EVAL_BACKEND, EVAL_USERNAME, EVAL_PASSWORD, EVAL_TICKET), and
  PY_FILES   the backend's files folder on disk, default three folders above this repository
             (<files>/modules/fine-tune-hyperlambda/generator-eval)

Run it with the Python that has python/requirements.txt installed: answers run with the same interpreter.
"""
import glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL = os.path.dirname(HERE)
FILES = os.path.abspath(os.environ.get("PY_FILES") or os.path.join(EVAL, "..", "..", ".."))
SANDBOX = shutil.which("sandbox-exec")

args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
run_id = args.pop(0)
answers = None
if args[:1] == ["--answers"]:
    answers = os.path.abspath(args[1])
    args = args[2:]
nums = [int(x) for x in args] or sorted(
    int(f[:3]) for f in os.listdir(os.path.join(EVAL, "tests", "python-comparable")) if f.endswith(".hl"))

sys.argv = ["judge.py", run_id] + [str(n) for n in nums]
os.chdir(EVAL)
sys.path.insert(0, EVAL)
import judge  # noqa: E402
import harness  # noqa: E402

if answers:
    for f in glob.glob(os.path.join(answers, "[0-9][0-9][0-9].py")):
        shutil.copy(f, os.path.join(judge.GEN, os.path.basename(f)[:3] + ".hl"))
LAST_ERROR = {}


def py_run(num, args=None, headers=None):
    req = {"code": os.path.join(judge.GEN, "%03d.hl" % num), "args": args or {}, "headers": headers or {}}
    env = dict(os.environ, PYEVAL_FILES=FILES, MPLCONFIGDIR=os.path.join("/tmp", "pyeval-mpl"), PYTHONDONTWRITEBYTECODE="1")
    cmd = [sys.executable, os.path.join(HERE, "runner.py")]
    if SANDBOX:
        cmd = [SANDBOX, "-f", os.path.join(HERE, "sandbox.sb"), "-D", "FILES=" + os.path.realpath(FILES)] + cmd
    p = None
    try:
        p = subprocess.run(cmd, input=json.dumps(req), capture_output=True, text=True, timeout=120, env=env, cwd="/tmp")
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        o = harness.Out("<<TIMEOUT>> python answer ran over 120 s"); o.status = 599; o.headers = {}; o.cookies = []
        return o
    except Exception as e:
        o = harness.Out(json.dumps({"message": "runner failed: %s %s" % (e, ((p and p.stderr) or "")[-300:])}))
        o.status = 500; o.headers = {}; o.cookies = []
        return o
    for entry in r.get("logs", []):
        level = entry["level"] if entry["level"] in ("info", "error", "debug", "fatal") else "info"
        code = "log.%s:%s" % (level, harness.hl_str(entry["message"]))
        for k, v in entry["args"].items():
            code += "\n   %s:%s" % (k, harness.hl_str(v))
        harness.hl(code)
    if r.get("error"):
        LAST_ERROR["%03d" % num] = r["error"]
    o = harness.Out(r["body"])
    o.status = r["status"]
    o.headers = {k.lower(): v for k, v in r["headers"].items()}
    o.cookies = r["cookies"]
    return o


judge.run = py_run
judge.identical_to_reference = lambda n: False
for o in judge.O.values():
    o.pop("convention", None)
harness.generate_suite = lambda run_id, numbers: harness.run_dir(run_id)
gen_meta = os.path.join(judge.GEN, "_generation.json")
if not os.path.exists(gen_meta):
    json.dump({}, open(gen_meta, "w"))
if not SANDBOX:
    print("sandbox-exec not found: answers run WITHOUT a sandbox", flush=True)

judge.main()
errors_path = os.path.join(judge.GEN, "_python_errors.json")
errors = json.load(open(errors_path)) if os.path.exists(errors_path) else {}
for n in nums:
    errors.pop("%03d" % n, None)
errors.update(LAST_ERROR)
json.dump(dict(sorted(errors.items())), open(errors_path, "w"), indent=1)
