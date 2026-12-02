import fcntl
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runtime import path


def handle(args, request, response):
    workdir = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir"))
    workdir.mkdir(parents=True, exist_ok=True)
    log_file = workdir / "log.txt"
    lock_file = workdir / "eval.log.lock"

    def append_entry(_):
        with lock_file.open("a") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            contents = log_file.read_text(encoding="utf-8")
            log_file.write_text(contents + "entry\n", encoding="utf-8")

    # Keep overlapping requests from resetting the file during this run.
    with log_file.open("a+", encoding="utf-8") as run_lock:
        fcntl.flock(run_lock.fileno(), fcntl.LOCK_EX)
        run_lock.truncate(0)

        with ThreadPoolExecutor(max_workers=5) as executor:
            list(executor.map(append_entry, range(5)))

        return log_file.read_text(encoding="utf-8").splitlines().count("entry")
