from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    def uppercase(text):
        try:
            text.upper()
            return "ok"
        except Exception:
            return "failed"

    def fail():
        try:
            raise RuntimeError("boom")
        except Exception:
            return "failed"

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [
            pool.submit(uppercase, "a"),
            pool.submit(fail),
            pool.submit(uppercase, "c"),
        ]
        return [future.result() for future in futures]
