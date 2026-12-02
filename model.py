#!/usr/bin/env python3
"""
Asks the model under test for code. The judge calls generate() once per test, so you can simply run judge.py. To
generate everything first, in parallel, run this file; judge.py then judges what is already generated.

Two kinds of model:

  EVAL_MODEL=magic python3 model.py <run-id> [threads]
      Magic's own Hyperlambda generator, the service every Magic installation calls when it generates Hyperlambda
      (MAGIC_GENERATOR below). It needs no key. It has its own instructions, so system-message.md is not sent.

  EVAL_MODEL_URL=https://.../v1/chat/completions EVAL_MODEL=<name> EVAL_MODEL_KEY=<key> python3 model.py <run-id> [threads]
      Any model behind an OpenAI compatible chat completions API, at temperature 0, with the system message in
      system-message.md. EVAL_MODEL_KEY is optional and sent as a bearer token; never commit it.
"""
import os, re, sys, json, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import harness

SYSTEM = open(os.path.join(harness.EVAL, "system-message.md")).read()
MAGIC_GENERATOR = "https://ainiro.io/magic/modules/hyperlambda-generator/chat"


def unfence(text):
    """The code inside a Markdown code fence, when the model used one anyway."""
    m = re.search(r"```[a-z]*\n(.*?)(```|$)", text, re.S)
    return (m.group(1) if m else text).strip("\n") + "\n"


def generate(prompt):
    url, name = os.environ.get("EVAL_MODEL_URL"), os.environ.get("EVAL_MODEL")
    # A named client: Cloudflare in front of Magic's generator refuses Python's default user agent
    headers = {"Content-Type": "application/json", "User-Agent": "hyperlambda-generator-eval/1.0"}
    if name == "magic":
        # Magic's generator takes the prompt and answers {"result": "<code>", "finish_reason": "..."}
        url, body, answer = MAGIC_GENERATOR, {"prompt": prompt}, lambda r: r["result"]
    elif url and name:
        body = {"model": name, "temperature": 0, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
        answer = lambda r: r["choices"][0]["message"]["content"]
        if os.environ.get("EVAL_MODEL_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["EVAL_MODEL_KEY"]
    else:
        raise SystemExit("set EVAL_MODEL=magic, or EVAL_MODEL_URL and EVAL_MODEL (see model.py)")
    req = urllib.request.Request(url, json.dumps(body).encode(), method="POST", headers=headers)
    err = ""
    for i in range(4):
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                text = answer(json.loads(r.read())).replace("\r\n", "\n")
                return unfence(text), round(time.time() - t, 1)
        except urllib.error.HTTPError as e:
            err = "HTTP %d %s" % (e.code, e.read()[:300].decode("utf-8", "replace"))
            if e.code < 500 and e.code != 429:
                return None, err
        except Exception as e:
            err = str(e)
        time.sleep(5 * 2 ** i)
    return None, err


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = harness.run_dir(sys.argv[1])
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    numbers = sorted(int(k) for k in json.load(open(os.path.join(harness.EVAL, "expected-results.json"))))
    todo = [n for n in numbers if not os.path.exists(os.path.join(out, "%03d.hl" % n))]
    meta_path = os.path.join(out, "_generation.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}

    def one(n):
        name = "%03d.hl" % n
        code, info = generate(harness.prompt_of(harness.test_file(n)))
        if code is None:
            print("%s GENERATION FAILED %s" % (name, info), flush=True)
            return name, {"error": info}
        open(os.path.join(out, name), "w").write(code)
        print("%s generated %.1fs" % (name, info), flush=True)
        return name, {"seconds": info}

    with ThreadPoolExecutor(threads) as pool:
        for name, m in pool.map(one, todo):
            meta[name] = m
    json.dump(meta, open(meta_path, "w"), indent=1)
    print("generated %d, failed %d" % (sum(1 for m in meta.values() if "seconds" in m), sum(1 for m in meta.values() if "error" in m)))


if __name__ == "__main__":
    main()
