from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import fcntl

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/log.txt"))
    lock_path = file_path.with_name("eval.log.lock")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text("", encoding="utf-8")

    def append_entry():
        with lock_path.open("a+", encoding="utf-8") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                contents = file_path.read_text(encoding="utf-8")
                file_path.write_text(contents + "entry\n", encoding="utf-8")
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(append_entry) for _ in range(5)]
        for future in futures:
            future.result()

    return sum(
        1
        for line in file_path.read_text(encoding="utf-8").splitlines()
        if line == "entry"
    )
