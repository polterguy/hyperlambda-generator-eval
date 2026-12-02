from concurrent.futures import ThreadPoolExecutor


def _run_branch(text):
    try:
        if text is None:
            raise RuntimeError("boom")
        text.upper()
    except Exception:
        return "failed"
    return "ok"


def handle(args, request, response):
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(_run_branch, text) for text in ("a", None, "c")]
        return [future.result() for future in futures]
