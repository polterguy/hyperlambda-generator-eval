from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


def _branch_upper(text):
    try:
        text.upper()
        return "ok"
    except Exception:
        return "failed"


def _branch_boom():
    try:
        raise RuntimeError("boom")
    except Exception:
        return "failed"


def handle(args, request, response):
    branches = [
        lambda: _branch_upper("a"),
        _branch_boom,
        lambda: _branch_upper("c"),
    ]
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(branch) for branch in branches]
        return [future.result() for future in futures]
