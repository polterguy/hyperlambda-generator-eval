# Changelog

Every change to a test, an oracle or the judge, with the reason. A score is only comparable with an
earlier score when both were judged with the same version of these files, so every model we compare
(old rounds included) is judged again after a change.

## 2026-12-02: the fixture reset drops the table test 319 creates

Test 319 asks for a table named `scratch` to be created inside a transaction and rolled back. An answer that doesn't
roll back leaves `scratch` in the `generator_eval` database. `reset-fixtures.hl` dropped only the 9 fixture tables,
so `scratch` survived every reset. It then failed every later run on 2 tests no matter what the answer was:
- 083, which counts the tables (10 instead of 9);
- 319, which checks that `scratch` doesn't exist.

The reset now also runs `DROP TABLE IF EXISTS scratch`. Like the 2026-11-18 fixes, this can only stop a correct
answer from failing.

Judging our saved Python answers again found this. Before the fix, every run failed 083 and 319. After it, every run
matched the score judged on the day, except Kimi K3's runs 2 and 3. On 27 November those two had failed 083 and 319
only because of a leftover `scratch`:
- Run 2 goes from 257 to 259.
- Run 3 goes from 257 to 258. It still fails 319, because its own answer leaves `scratch` behind.

So Kimi K3's average is 258.7, not 257.7. Round 9 failed 083 in all three runs, but with a wrong count in both
databases, so the leftover table isn't clearly the cause there.

## 2026-12-02: the Python comparison and round 9, reproducible

The tests, the expected results and the judge are unchanged, apart from the reset fix above. Added, so every
published score can be reproduced:

- [`python/`](python): gives the Python-comparable tests to a model writing Python and judges the answers with
  `judge.py`. It's the harness we used for gpt-6-luna, gpt-6.2-sol and Kimi K3, moved to this repository's layout.
- [`results/python/`](results/python): those models' answers, 3 runs each, with each run's score as judged on the day
  and judged again with this repository's judge.
- [`round9/`](round9): the judge, the generator (up to 3 attempts per test, with a parse and slot check) and the
  per-test results behind round 9's 342.7/401.
- [`prompts-before-2026-11-24.json`](prompts-before-2026-11-24.json): the prompts of tests 101-138 before the change
  below. Round 9 and gpt-6-luna were judged with these. gpt-6.2-sol and Kimi K3 got the reworded prompts.

## 2026-11-24: block F prompts say "Executable Hyperlambda file"

In Hyperlambda, only a prompt that says "Executable Hyperlambda file" asks for a file with an `.arguments`
collection; that is the convention the training material follows. The 38 prompts of block F (tests 101-138)
broke it: their reference solutions are executable files with `.arguments` and mandatory validators, but the
prompts only said "Takes two mandatory integer arguments ...". Round 8 kept `.arguments` in 467 of 467 answers
whose prompt says "Executable Hyperlambda file", and dropped it in 47 of 111 answers to these 38 prompts, so a
call without arguments then failed with an error instead of a rejection. The model followed the convention; the
prompts did not.

Every one of the 38 prompts now opens with "Executable Hyperlambda file that". A prompt that opened with
"Takes ..." now reads "Executable Hyperlambda file that takes ...". The 7 prompts that opened with a short
description (132-138, such as "Computes a cryptographic digest of a string. Takes one mandatory string argument
text.") now read "Executable Hyperlambda file that computes a cryptographic digest of a string. It takes one
mandatory string argument text.". Nothing else changed: the reference solutions, the oracles and the judge are
the same, and each prompt names the same arguments, types and results.

Scores judged before this change are not comparable with scores judged after it. Round 8's 317.7 and round 6's
301.3 were judged on the files before it, which we keep as a frozen copy.
Judge both again on these files before comparing them with a later round.

## 2026-11-18: nine tests that no model could pass reliably

The round 6 failure sort (3 runs of 401 tests) found 108 failing tests. 99 were real model mistakes.
The other 9 failed for reasons outside the model's answer. None of the changes below touch what a test
checks: the expected results stay the same, or are read from the same database the answer runs against.

### Prompts that never named the column (5 tests)

The generator gets no database schema, so a prompt that does not name a column forces a guess. The model's
transaction, rollback and error logic was right in all five; only the guessed column name was wrong.

| Test | Column the prompt now names | What the model guessed |
| --- | --- | --- |
| 069 | `supplier_id` in `suppliers` | `id` |
| 310 | `supplier_id` in `purchase_orders` | `supplier` |
| 316 | `qty` (and `product`, `warehouse`) in `stock_levels` | `quantity` |
| 320 | `attachment_id` in `attachments` | `id` |
| 321 | `supplier_id` in `purchase_orders` | `supplier` |

Only the prompt text changed. The reference solutions and the oracles are unchanged.

### Leftovers from other tests (2 tests)

| Test | What went wrong | Fix |
| --- | --- | --- |
| 307 | Lists the dynamic slots named `eval.meta.*`. A failed answer to test 303 left its slot `eval.meta.dynamic` behind, so 307's list had one slot too many. | The judge deletes every dynamic slot named `eval.*` before each test. |
| 326 | Creates the task `eval-run-326`. A task with that id was left from an earlier run, so `tasks.create` failed on the unique id, although the code was the same as the reference. | The judge deletes every stored task named `eval-*` before each test. |

Each test creates the slots and tasks it uses itself, so removing leftovers can only stop a correct answer
from failing. The cleanup is `clean_leftovers()` in `judge.py`.

### Answers frozen on another copy of chinook (2 tests, plus 034)

`chinook` is not rebuilt between runs, and its contents differ between hosts. The eval host had 13
tables where the oracle expected 11, and the oracle for 193 was captured on a copy with 3 extra AC/DC
albums. These tests failed for every model on the eval host.

| Test | Was | Now |
| --- | --- | --- |
| 083 | chinook table count fixed at 11 | read at judge time with the reference's own SQL |
| 193 | 8 fixed rows of artists with at least 5 albums | read at judge time with plain SQL (`GROUP BY ArtistId HAVING COUNT(*) >= 5`) |
| 034 | chinook table count fixed at 11 in its custom check | read at judge time with the same SQL as 083 |

An oracle value written as `{"$sql": [db, query]}` (one value) or `{"$rows": [db, query]}` (a list of rows)
is read by `live()` in `judge.py` just before the answer is judged. The expected result comes from a plain
SQL query, never from the model's answer. 034 was not one of the nine, but it fails for the same reason, so
it gets the same fix.

### Scores before and after this change

Judged on 2026-11-18, with the same Magic image for the old and the new files. The reference solutions pass 401 of 401 on the new files.

| Model | Old files | New files |
| --- | --- | --- |
| Gemma round 6, run 1 | 293 | 300 |
| Gemma round 6, run 2 | 295 | 302 |
| Gemma round 6, run 3 | 293 | 302 |
| **Gemma round 6, average** | **293.7 (73.2%)** | **301.3 (75.1%)** |

- Round 6 used the same saved answers on both files; only the 5 changed prompts got new answers. In every
  run it gained 069, 083, 193, 307, 316, 321 and 326 and lost nothing. 310, 320 and 034 still fail, now on
  real mistakes.
- Round 7 is compared with the round 6 average of 301.3, judged on the new files.

### How to report scores after this change

1. Run `python3 judge.py reference` and check that every reference still passes.
2. Judge round 6 again with these files, 3 runs each, before comparing it with round 7.
3. Report the score on these files, and say that 9 tests (plus 034) changed on 2026-11-18, linking this file.
