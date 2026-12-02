from concurrent.futures import ThreadPoolExecutor


def _record(branch):
    try:
        branch()
    except Exception:
        return "failed"
    return "ok"


def _branch_a():
    "a".upper()


def _branch_b():
    raise Exception("boom")


def _branch_c():
    "c".upper()


def handle(args, request, response):
    branches = (_branch_a, _branch_b, _branch_c)
    with ThreadPoolExecutor(max_workers=len(branches)) as pool:
        futures = [pool.submit(_record, branch) for branch in branches]
        return [future.result() for future in futures]
