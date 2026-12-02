# Hyperlambda generator eval

401 plain-English programming tasks that measure a model writing [Hyperlambda](https://hyperlambda.dev) by
**executing** what it writes. The judge sends each task to the model, deploys the answer as a real HTTP endpoint on a
[Magic](https://github.com/polterguy/magic) backend, invokes it with typed arguments, and compares the result with the
expected result. A task passes only when the code runs and returns the right answer. Nothing is judged by reading the
code.

Every test file is one task: a comment holding the prompt, followed by a reference solution that passes the test.

## The tests

| Folder | Tests | What they are |
|---|---:|---|
| [`tests/python-comparable/`](tests/python-comparable) | 277 | Tasks plain Python can also do: databases, files, HTTP, scraping, strings, maths, cryptography, threads, images. The same prompts can be given to a model writing Python. |
| [`tests/magic-only/`](tests/magic-only) | 124 | Tasks that need Magic itself: code that generates HTTP endpoints, sandboxes and whitelists, dynamic slots and slot introspection, scheduled tasks, the cache, execution limits. |
| [`tests/external/`](tests/external) | 1 | Test 076, which posts to an outside echo service. It is judged, but not counted in any score. |

The core score is the 401 tests of the first two folders. The judge reports it, plus the two folders' scores
separately.

Each file is named after its test number and what it does, such as
`tests/python-comparable/001-read-suppliers-sorted.hl`. The number is what everything else refers to: the expected
results, the blocks below, and the scores.

## Running it

You need a Magic backend and Python 3 (standard library only).

1. **Start Magic.** Clone [Magic](https://github.com/polterguy/magic) and run the backend (`cd backend && dotnet run`,
   .NET 10), which serves its API on `http://localhost:5000`. The judge logs in as root, with Magic's default
   password `root` unless you set `EVAL_PASSWORD`.

2. **Clone this repository into the backend's files folder, at exactly this path:**

   ```bash
   git clone https://github.com/polterguy/hyperlambda-generator-eval.git backend/files/modules/fine-tune-hyperlambda/generator-eval
   ```

   The prompts name files and endpoints below `/modules/fine-tune-hyperlambda/generator-eval/`, so the path is part
   of the tests: 144 of them name it. Cloning anywhere else breaks them.

3. **Check the setup** by judging the reference solutions themselves. Every test should pass:

   ```bash
   cd backend/files/modules/fine-tune-hyperlambda/generator-eval
   python3 judge.py reference
   ```

4. **Judge Magic's Hyperlambda generator.** No key needed:

   ```bash
   EVAL_MODEL=magic python3 judge.py my-run
   ```

   This sends each prompt to `https://ainiro.io/magic/modules/hyperlambda-generator/chat`, the generator every Magic
   installation calls when it generates Hyperlambda, and judges what it answers. The service has its own
   instructions, so `system-message.md` is not sent. It is a live service that we update, so a score measures the
   generator as it was on the day of the run; write the date next to the score.

5. **Or judge any other model.** Any model behind an OpenAI compatible chat completions API works:

   ```bash
   EVAL_MODEL_URL=https://your-host/v1/chat/completions EVAL_MODEL=your-model EVAL_MODEL_KEY=your-key python3 judge.py my-run
   ```

   The model gets the system message in [`system-message.md`](system-message.md) and the prompt, at temperature 0.

Either way, the judge asks for each test's code once. To generate all answers first, in parallel, run
`python3 model.py my-run 8` with the same variables; `judge.py my-run` then judges what is already generated. Pass
test numbers after the run name to judge only those, e.g. `python3 judge.py my-run 1 2 101`.

The generated code is kept in `runs/<run>/`, and the score, the score per block and every failed test with the reason
it failed in `scores/<run>.json`. We report the average of three runs.

### Settings

| Variable | Default | What it is |
|---|---|---|
| `EVAL_MODEL` | | `magic` for Magic's Hyperlambda generator, or the model name an OpenAI compatible API expects |
| `EVAL_MODEL_URL` | | The chat completions URL of the model under test (not used with `magic`) |
| `EVAL_MODEL_KEY` | | The API key, if the API needs one. Never commit it |
| `EVAL_BACKEND` | `http://localhost:5000/magic` | The Magic backend's API root |
| `EVAL_USERNAME`, `EVAL_PASSWORD` | `root`, `root` | The root user the judge logs in as |
| `EVAL_TICKET` | | A root ticket (JWT) to use instead of logging in |

### Safety

The judge runs model-written code with root rights on the backend: through [`execute.post.hl`](execute.post.hl),
which only root may invoke, and as endpoints it deploys. Use a local backend you can throw away, never a production
one, and don't expose it to the network while the eval runs.

The tests write below `workdir/`, `endpoints/` and `deployed/` in this folder, recreate the `generator_eval` SQLite
database before every run ([`reset-fixtures.hl`](reset-fixtures.hl)), and some of them write to the `chinook`
database that ships with Magic. Tests in blocks R, T and W create dynamic slots, tasks and cache entries named
`eval.*` or `eval-*`, and remove them again.

### Tests that use the internet

Tests 076, 139-185 and 389-404 fetch public websites (jsonplaceholder.typicode.com, pokeapi.co, books.toscrape.com,
quotes.toscrape.com, scrapethissite.com, crawler-test.com and webscraper.io), so their results depend on those sites
being up and unchanged. Every other test only uses the backend, its databases and the local fixtures.

## Files

| Path | What it is |
|---|---|
| `tests/<folder>/NNN-name.hl` | The tests: the prompt as a comment, then the reference solution |
| [`expected-results.json`](expected-results.json) | Per test number: the arguments to send and the result to expect |
| [`judge.py`](judge.py) | Generates, deploys, invokes and judges, and prints the scores |
| [`harness.py`](harness.py) | Plumbing for the judge: finding tests, logging in, deploying and invoking endpoints |
| [`model.py`](model.py) | Asks the model under test for code: Magic's generator, or any OpenAI compatible API |
| [`system-message.md`](system-message.md) | The system message every prompt is sent with |
| [`execute.post.hl`](execute.post.hl) | The root-only endpoint the judge runs Hyperlambda through |
| [`reset-fixtures.hl`](reset-fixtures.hl) | Recreates the `generator_eval` database and the files in `workdir/` before every run |
| [`fixtures/`](fixtures) | Endpoints some tests call: `echo` (answers every verb with what it got) and `page` (a small HTML page) |
| [`CHANGELOG.md`](CHANGELOG.md) | Every change to a test, an expected result or the judge, with the reason |
| [`prompts-before-2026-11-24.json`](prompts-before-2026-11-24.json) | The prompts of tests 101-138 before the 2026-11-24 rewording |
| [`python/`](python) | Gives the Python-comparable tests to a model writing Python and judges its answers with this judge |
| [`results/python/`](results/python) | gpt-6-luna, gpt-6.2-sol and Kimi K3: every answer and per-test result of 3 runs each |
| [`round9/`](round9) | The exact judge, generator and per-test results behind round 9's published score |

## Blocks

The tests are numbered in blocks by topic. A block's score is in every score file.

| Block | Tests | Covers |
|---|---|---|
| A | 001-025 | CRUD, meta, aggregates and filters on the `generator_eval` schema |
| B | 026-050 | Hyperlambda that generates endpoints, and database meta |
| C | 051-070 | Output contracts: exact field names and shapes |
| D | 071-085 | Composition: scrape, import, CSV, MIME, tasks, dynamic slots |
| E | 086-100 | Negative space and over-correction |
| F | 101-138 | Strings, math, crypto, dates, lists and validation |
| G | 139-159 | HTTP JSON APIs and HTML scraping |
| H | 160-190 | Reading and writing CSV, JSON, YAML, XML and HTML files |
| I | 191-200 | `chinook` endpoints with arguments, including writes |
| J | 201-209 | Cryptography round trips: RSA, AES, sign/verify, password hashing, secure random |
| K | 210-224 | Files and folders: listing, searching, copying, moving, deleting, binary data, streams |
| L | 225-229 | HTML to Markdown, from strings, files and an HTTP response |
| M | 230-241 | HTTP PUT, PATCH, DELETE and POST against the `echo` fixture |
| N | 242-257 | Validators, authentication tickets, request headers and cookies, response status, headers and cookies |
| O | 258-270 | Configuration, dates, strings, JSON and YAML conversion, HTML to PDF |
| P | 271-278 | Threads, semaphores, executing files and dynamic slots (275 and 276 were dropped) |
| Q | 279-293 | Sandboxes: whitelisted vocabularies, pinned arguments, injected values, refusals |
| R | 294-308 | Meta-programming: parsing, building and evaluating code, slot signatures, dynamic slots |
| S | 309-323 | SQLite transactions (commit, rollback, rollback on error) and the SQLite-specific slots |
| T | 324-338 | Scheduled tasks, the cache, executing files, execution time limits, contexts |
| U | 339-348 | Images (size, resize, crop, convert, QR codes, charts) and MIME messages |
| V | 349-373 | More endpoint generators, judged by calling the endpoints they create |
| W | 374-388 | Threads (join, fork, semaphores) and error handling (try, catch, finally, throw) |
| X | 389-404 | Scraping single pages, and scanning sitemaps and sitemap indexes, following them to pages |

## Expected results

Each test has a list of cases with the arguments to send and the result to expect. A case compares a plain `value`,
named fields of a returned object, a list (`valueList`, `valueSet`), or expects a 4xx rejection (`throws`). It can
also check the HTTP status (`httpStatus`), response headers (`responseHeaders`) and cookies (`setCookie`), and send
request headers or cookies (`sendHeaders`). Text compares with CRLF and LF line endings treated as equal. Tests that
change files or data set `mutates`, so the fixtures are reset after them.

| Key | Checks |
|---|---|
| `sqlCheck` | `[database, SQL, expected]`: a scalar query run after the case returns the expected text |
| `listFields` | Named fields of a returned object holding lists, compared in any order |
| `fileExists` | `{path: true or false}`: whether each file exists after the case |
| `log` | One of the three latest log entries has this content |

A generator test (`"generator": true`) runs with an empty `endpoints/` folder, and its `calls` invoke the endpoints
it created, each with a `method`, a `path` below `endpoints/`, optional `args`, and `"auth": false` to call without a
token. A call is judged with the same keys as a case.

## Results

Round 9 of our fine-tune of Google's Gemma 4 26B-A4B (about 4B active parameters per token), tested on 29 November
2026, average of three runs:

| Tests | Passed |
|---|---|
| All 401 | 85.5% (342.7) |
| 277 Python-comparable | 92.7% (256.7) |
| 124 Magic-only | 69.4% (86.0) |

On the 277 Python-comparable tests, frontier models writing Python got the same prompts and the same judge, also
three runs each:

| Model | Language | Passed |
|---|---|---|
| gpt-6.2-sol | Python | 94.3% (261.3) |
| Kimi K3 | Python | 93.4% (258.7) |
| **Our round 9** | **Hyperlambda** | **92.7% (256.7)** |
| gpt-6-luna | Python | 91.5% (253.3) |

The method, the results per area and the failures on both sides are in
[Hyperlambda 92.7%, Python 91.5%: Our 4B-Active Model Overtakes gpt-6-luna](https://hyperlambda.dev/blog/hyperlambda-92-7-percent-python-91-5-percent-our-4b-active-model-overtakes-gpt-6-luna).
We wrote the tests ourselves.

Every score here can be reproduced from this repository:
- The Python harness, the settings each model ran with, and every model's answers and per-test results are in
  [`python/`](python) and [`results/python/`](results/python).
- Round 9's exact judge, generator (with its 3 attempts per test) and per-test results are in [`round9/`](round9).

On 2026-11-24 the prompts of block F (tests 101-138) were reworded ([CHANGELOG.md](CHANGELOG.md)). Which version
each score saw:

| Score | Block F prompts |
|---|---|
| Round 9 and gpt-6-luna | Before the rewording. The old prompts are in [`prompts-before-2026-11-24.json`](prompts-before-2026-11-24.json) |
| gpt-6.2-sol and Kimi K3 | After the rewording, as in this repository |

Nothing else about the tests or expected results differs between the two.

Kimi K3 was first published as 93.0% (257.7). On 27 November, two of its runs lost two tests to a table an
earlier answer had left in the database, which the fixture reset now removes ([CHANGELOG.md](CHANGELOG.md),
2026-12-02).

## License

MIT, see [LICENSE](LICENSE).
