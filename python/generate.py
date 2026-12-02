#!/usr/bin/env python3
"""
Asks a model, zero-shot, to answer every Python-comparable test in Python.

    PY_MODEL=gpt-6-luna PY_MODEL_KEY=... python3 python/generate.py <run-id> [test numbers]

Each prompt is the test's own prompt, exactly as the Hyperlambda generator gets it, with the word "Hyperlambda"
replaced by "Python". The same system message (python/system-message.md) goes with every prompt: it only describes
the environment the code runs in, never a single test. Answers go to runs/<run-id>/NNN.hl, the judge's own layout
(the files hold Python), and the time and token usage of every answer to runs/<run-id>/_generation.json. An answer
that already exists is not asked for again, so a run that lost answers to rate limits can be filled in.

Settings, from environment variables:

  PY_MODEL       the model name the API expects, e.g. gpt-6-luna, gpt-6.2-sol or moonshotai/kimi-k3
  PY_MODEL_URL   an OpenAI compatible base URL ending in /v1, e.g. https://openrouter.ai/api/v1; the request goes
                 to <url>/chat/completions with max_tokens. Without it, the OpenAI Responses API is used
                 (https://api.openai.com/v1/responses with max_output_tokens)
  PY_MODEL_KEY   the API key, sent as a bearer token. Never commit it
  PY_PROMPTS     "current" (default) for the prompts in tests/, or "before-2026-11-24" for the prompts of block F
                 (tests 101-138) as they were before that day's rewording (prompts-before-2026-11-24.json)

No temperature, reasoning effort or seed is sent, so each API's defaults apply. At most 16000 output tokens. A reply
is asked for once; only HTTP 429, 500, 502 and 503 are retried, up to 3 more times after 10, 20 and 30 seconds. The
code is the first ```python block of the reply, or the whole reply when it has none.
"""
import concurrent.futures, json, os, re, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL = os.path.dirname(HERE)
sys.path.insert(0, EVAL)
import harness  # noqa: E402

MODEL = os.environ.get("PY_MODEL")
BASE_URL = os.environ.get("PY_MODEL_URL", "").rstrip("/")
KEY = os.environ.get("PY_MODEL_KEY", "")
PROMPTS = os.environ.get("PY_PROMPTS", "current")
INSTRUCTION = open(os.path.join(HERE, "system-message.md")).read().rstrip("\n")
OLD = {}
if PROMPTS == "before-2026-11-24":
    OLD = json.load(open(os.path.join(EVAL, "prompts-before-2026-11-24.json")))
elif PROMPTS != "current":
    raise SystemExit("PY_PROMPTS is current or before-2026-11-24")


def python_comparable():
    folder = os.path.join(harness.TESTS, "python-comparable")
    return sorted(int(f[:3]) for f in os.listdir(folder) if f.endswith(".hl"))


def prompt(num):
    text = OLD.get("%03d" % num) or harness.prompt_of(harness.test_file(num))
    return re.sub(r"\bHyperlambda\b", "Python", text)


def ask(text):
    messages = [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": text}]
    if BASE_URL:
        url, body = BASE_URL + "/chat/completions", {"model": MODEL, "max_tokens": 16000, "messages": messages}
    else:
        url, body = "https://api.openai.com/v1/responses", {"model": MODEL, "max_output_tokens": 16000, "input": messages}
    for attempt in range(4):
        r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
            "Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=600) as res:
                return json.loads(res.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError("HTTP %d %s" % (e.code, e.read()[:300]))


def code_of(resp):
    if "choices" in resp:
        text = resp["choices"][0]["message"].get("content") or ""
    else:
        text = "".join(c.get("text", "") for o in resp.get("output", []) if o.get("type") == "message"
                       for c in o.get("content", []))
    m = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip() + "\n"


def main():
    if len(sys.argv) < 2 or not MODEL:
        sys.exit(__doc__)
    run_id = sys.argv[1]
    nums = [int(x) for x in sys.argv[2:]] or python_comparable()
    out = harness.run_dir(run_id)
    meta_path = os.path.join(out, "_generation.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}

    def one(n):
        name = "%03d.hl" % n
        if os.path.exists(os.path.join(out, name)):
            return name, None
        t = time.time()
        try:
            resp = ask(prompt(n))
            open(os.path.join(out, name), "w").write(code_of(resp))
            return name, {"seconds": round(time.time() - t, 1), "usage": resp.get("usage")}
        except Exception as e:
            return name, {"error": str(e)[:300]}

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for name, info in pool.map(one, nums):
            if info is None:
                continue
            meta[name] = info
            print(name, "FAILED " + info["error"] if "error" in info else "%.0fs" % info["seconds"], flush=True)
    json.dump(meta, open(meta_path, "w"), indent=1)


if __name__ == "__main__":
    main()
