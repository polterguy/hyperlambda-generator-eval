from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    def run(text=None, fail=False):
        try:
            if fail:
                raise Exception("boom")
            text.upper()
            return "ok"
        except Exception:
            return "failed"

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(run, "a"),
            executor.submit(run, fail=True),
            executor.submit(run, "c"),
        ]
        return [future.result() for future in futures]
