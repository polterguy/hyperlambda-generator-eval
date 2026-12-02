from concurrent.futures import ThreadPoolExecutor


def _uppercase(text):
    return text.upper()


def _boom():
    raise RuntimeError("boom")


def _record(action, *args):
    try:
        action(*args)
    except Exception:
        return "failed"
    return "ok"


def handle(args, request, response):
    with ThreadPoolExecutor(max_workers=3) as executor:
        branches = [
            executor.submit(_record, _uppercase, "a"),
            executor.submit(_record, _boom),
            executor.submit(_record, _uppercase, "c"),
        ]
        return [branch.result() for branch in branches]
