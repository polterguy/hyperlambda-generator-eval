from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    def branch(text=None, fail=False):
        try:
            if fail:
                raise RuntimeError("boom")
            text.upper()
            return "ok"
        except Exception:
            return "failed"

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(branch, "a"),
            executor.submit(branch, fail=True),
            executor.submit(branch, "c"),
        ]
        return [future.result() for future in futures]
