# The Python comparison

This folder lets anyone give the 277 tests in [`tests/python-comparable/`](../tests/python-comparable) to a model
writing **Python**, and judge its answers with the same judge and the same expected results as Hyperlambda. We used
it for gpt-6-luna, gpt-6.2-sol and Kimi K3. Their answers and results are in
[`results/python/`](../results/python).

## How it works

1. [`generate.py`](generate.py) sends each test's own prompt, with the word "Hyperlambda" replaced by "Python", plus
   one fixed system message, [`system-message.md`](system-message.md). That message only describes the environment
   the code runs in, never a single test:
   - a `handle(args, request, response)` function;
   - `HttpError` for failing with a status;
   - `path()` and `virtual()` for the paths the prompts use;
   - `db_path()` for the SQLite databases;
   - `log()`;
   - the installed packages.
2. [`pyjudge.py`](pyjudge.py) runs [`judge.py`](../judge.py) unchanged, except for one function. Where the judge would
   deploy a Hyperlambda endpoint and call it, [`runner.py`](runner.py) runs the Python answer instead, with the same
   arguments and headers, and hands back the same kind of HTTP response.
   - Every check is the judge's own: responses, status codes, headers, cookies, files, databases and log entries,
     against the same [`expected-results.json`](../expected-results.json).
   - The databases are the same SQLite files, recreated before every run.
   - The files the answers read and write are the backend's own.
   - The `echo` and `page` fixtures are called over HTTP, like the Hyperlambda answers call them.
   - Log entries are written into Magic's log, where the judge looks for them.
3. [`runtime.py`](runtime.py) is the small module answers import. [`runner.py`](runner.py) runs one answer per call,
   in a fresh process with a 120 second timeout.

Only two things differ from judging Hyperlambda:
- The one "convention" check, which looks for the Hyperlambda slot `validators.mandatory` in the code, is dropped.
  That test's cases still run.
- An answer identical to the reference solution can't be passed without running, since no Python answer is.

## Running it

Set up Magic and this repository as the main [README](../README.md) says, then:

```bash
python3 -m venv venv && venv/bin/pip install -r python/requirements.txt
PY_MODEL=gpt-6-luna PY_MODEL_KEY=sk-... venv/bin/python python/generate.py luna-python-1
venv/bin/python python/pyjudge.py luna-python-1
```

The score is written to `scores/<run>.json`, like any other run. Per test, pass or fail and why are in
`runs/<run>/_results.json`, and the exception of every answer that crashed is in `runs/<run>/_python_errors.json`.
Run `pyjudge.py` with the Python that has the requirements installed, since the answers run with it too.

| Variable | What it is |
|---|---|
| `PY_MODEL` | The model name the API expects |
| `PY_MODEL_URL` | An OpenAI compatible base URL ending in `/v1`, for example `https://openrouter.ai/api/v1`. Without it, the OpenAI Responses API is used |
| `PY_MODEL_KEY` | The API key. Never commit it |
| `PY_PROMPTS` | `current` (default), or `before-2026-11-24` for the block F prompts of tests 101-138 as they were before that day ([`prompts-before-2026-11-24.json`](../prompts-before-2026-11-24.json)) |
| `PY_FILES` | The backend's files folder on disk. Default: three folders above this repository |

The judge's own variables (`EVAL_BACKEND`, `EVAL_USERNAME`, `EVAL_PASSWORD`, `EVAL_TICKET`) work as usual.

**Safety.** On macOS each answer runs under `sandbox-exec` with [`sandbox.sb`](sandbox.sb). It may read anything and
use the network, but may only write to Magic's files folder and temporary folders. Other systems have no
`sandbox-exec`, so answers run without a sandbox there: use a machine you can throw away. It also runs model-written
code, like the main judge.

To judge the saved answers of our runs again:

```bash
venv/bin/python python/pyjudge.py sol-python-1 --answers results/python/sol-python-1
```

## The settings we used

All three models got the same system message and the same prompts. Each answer was asked for exactly once, with no
retry when the code was wrong. The setting names below are those of `generate.py`.

| | gpt-6-luna | gpt-6.2-sol | Kimi K3 |
|---|---|---|---|
| `PY_MODEL` | `gpt-6-luna` | `gpt-6.2-sol` | `moonshotai/kimi-k3` |
| API | OpenAI Responses API | OpenAI Responses API | OpenRouter (`PY_MODEL_URL=https://openrouter.ai/api/v1`) |
| Temperature, reasoning effort | not sent (API defaults) | not sent (API defaults) | not sent (provider defaults) |
| Output token limit | 16000 | 16000 | 16000 |
| Reasoning tokens per answer, on average | about 200, on every answer | about 22; 64 of 277 answers used any | about 450, on every answer |
| Generated | 24 November 2026, 09:20 to 09:46 WAT | 24 November 2026, 17:40 to 17:58 WAT | 27 November 2026, 09:20 to 10:13 WAT |
| `PY_PROMPTS` to reproduce | `before-2026-11-24` | `current` | `current` |

- Only HTTP 429, 500, 502 and 503 were retried, up to 3 more times after 10, 20 and 30 seconds.
- Kimi K3's runs 2 and 3 first lost 13 and 7 answers to OpenRouter rate limits. `generate.py` was run again, and it
  only asks for the answers that are missing.
- We didn't record which OpenRouter provider served Kimi K3.
- The answers ran on macOS (Darwin 24.6) with Python 3.12.7 and the packages in [`requirements.txt`](requirements.txt).

## Results

`results/python/<run>/` holds:
- every answer, as `NNN.py`;
- `_generation.json`, the time and token usage of each answer;
- `_score-original.json`, the score as judged on the day, with the judge of that day;
- `_results.json` and `_score.json`, the saved answers judged again on 2 December 2026 with this repository's judge.

| Model | Judged on the day | Average | Judged again on 2 December | Average |
|---|---|---|---|---|
| gpt-6.2-sol | 260 / 264 / 260 | 261.3 | 260 / 264 / 260 | 261.3 (94.3%) |
| Kimi K3 | 259 / 257 / 257 | 257.7 | 259 / 259 / 258 | 258.7 (93.4%) |
| gpt-6-luna | 254 / 253 / 253 | 253.3 | 254 / 253 / 253 | 253.3 (91.5%) |

The tests that fetch public websites (139-185, 389-404) depend on those sites on the day they run.

Judged again, every run scores exactly what it scored on the day, except Kimi K3's runs 2 and 3. On the day,
those two lost tests 083 and 319 to a table an earlier answer had left behind. The fixture reset now removes
that table ([CHANGELOG.md](../CHANGELOG.md), 2026-12-02).

## Things that favour one side

Favour Python:
- **More help in the system message.** Python's system message describes the environment in more detail than the
  Hyperlambda one. It says outright that "a mandatory argument that is missing or invalid must fail with a 4xx status".
- **More room.** Python had 16000 output tokens. Round 9's generator had 4096.
- **Reasoning.** All three Python models reason before answering. Gemma answers straight away.
- **Read access.** The answers could read any file, including the reference solutions in `tests/`. We found no sign
  that any answer did.
- **Lenient numbers.** `runner.py` turns a `Decimal` into a JSON number. Magic is strict about integer, decimal and
  double types.

Favour Hyperlambda:
- **Retries.** Round 9 had up to 3 attempts with a parse and slot check ([`round9/`](../round9)). Python had one attempt.
- **Magic conventions.** About 7 of the roughly 24 tests luna fails come from Magic conventions the prompts take for
  granted, not from wrong code:
  - Magic's exact Markdown style (225, 227, 229);
  - folders ending in "/" (214, 222);
  - what "size" means for Magic's QR codes (343);
  - .NET's "Cannot divide by zero" text (378).
- **Prompts written for Hyperlambda.** They were written for Hyperlambda, and only the language name was swapped.
