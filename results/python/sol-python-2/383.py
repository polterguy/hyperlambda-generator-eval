from concurrent.futures import ThreadPoolExecutor


def uppercase_a():
    return "a".upper()


def throw_error():
    raise RuntimeError("boom")


def uppercase_c():
    return "c".upper()


def record(branch):
    try:
        branch()
    except Exception:
        return "failed"
    return "ok"


def handle(args, request, response):
    branches = (uppercase_a, throw_error, uppercase_c)
    with ThreadPoolExecutor(max_workers=3) as executor:
        return list(executor.map(record, branches))
