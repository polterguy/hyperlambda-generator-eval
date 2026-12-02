# Round 9: the exact judge and generator behind 342.7/401

These are the files that produced round 9's published score, copied as they were on our GPU server. They are kept
for the record. To judge a model today, use the judge at the top of this repository.

| File | What it is |
|---|---|
| `eval_r9.sh` | The script that ran it, on 29 November 2026 from 00:47 to 01:14 UTC. It serves round 9 with vLLM, then judges all tests three times |
| `serve_hl.sh` | How the model is served: vLLM, Gemma 4 26B-A4B with the LoRA adapter `hl-lora-v9` as model `hl`, max model length 8192 |
| `generate-hyperlambda-gemma.hl` | The generator the judge called for every test (`HLGEN`), run on a local Magic backend |
| `judge.py`, `evallib.py` | The judge as it was then |
| `SOURCE_COMMIT` | Which revision of the tests and expected results was used |
| `score277.py` | Counts the passes on the 277 Python-comparable tests |
| `judge-gemma4-r9-fixed-{1,2,3}.log` | The three runs, one line per test |
| `runs/gemma4-r9-fixed-{1,2,3}/` | The generated code of every test, `_results.json` (pass or fail and why, per test) and `_generation.json` |

## Scores

| Run | All 401 | 277 Python-comparable |
|---|---|---|
| 1 | 343 | 257 |
| 2 | 342 | 256 |
| 3 | 343 | 257 |
| Average | 342.7 (85.5%) | 256.7 (92.7%) |

## How it differs from the judge at the top of this repository

- **Retries.** The generator makes up to 3 attempts per test:
  - The first attempt is at temperature 0.0 and the retries at 0.5, with top_p 1 and max_tokens 4096.
  - An attempt is kept only if it parses as Hyperlambda (`hyper2lambda`) and `hyperlambda.verify-slots` finds no unknown slot.
  - When all 3 fail it answers HTTP 502 "Could not generate valid Hyperlambda", and the test fails.
  - Separately, `evallib.generate` retries other errors (backend or model server unavailable) up to 3 times. It never retries the 502.
  - The judge at the top of this repository asks once per test and keeps whatever comes back.
- **System message.** The generator loads `/modules/fine-tune-hyperlambda/system-message.md`, which is byte-identical
  to [`system-message.md`](../system-message.md).
- **Test files.** `SOURCE_COMMIT` is the revision of 18 November 2026. That is **before** the block F rewording of
  24 November ([CHANGELOG.md](../CHANGELOG.md)):
  - Tests 101-138 had the prompts in [`prompts-before-2026-11-24.json`](../prompts-before-2026-11-24.json).
  - Every other prompt, every reference solution and every expected result is the same as in this repository.
  - The only local patch is the backend's port: 4444 instead of 5000, in `evallib.py`, in 12 prompts and in 2
    fixture URLs of the expected results.
- **Code execution.** This judge ran code through `slett.post.hl`, an endpoint with no authentication on a backend
  only reachable from the GPU server. The current judge uses the root-only [`execute.post.hl`](../execute.post.hl)
  instead. Don't copy the old way.
