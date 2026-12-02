from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

from runtime import path


_file_path = "/modules/fine-tune-hyperlambda/generator-eval/workdir/log.txt"
_locks = {"eval.log.lock": Lock()}
_request_lock = Lock()


def handle(args, request, response):
    log_file = Path(path(_file_path))

    def append_entry():
        with _locks["eval.log.lock"]:
            contents = log_file.read_text(encoding="utf-8")
            log_file.write_text(contents + "entry\n", encoding="utf-8")

    with _request_lock:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        log_file.write_text("", encoding="utf-8")

        with ThreadPoolExecutor(max_workers=5) as executor:
            branches = [executor.submit(append_entry) for _ in range(5)]
            for branch in branches:
                branch.result()

        return log_file.read_text(encoding="utf-8").splitlines().count("entry")
