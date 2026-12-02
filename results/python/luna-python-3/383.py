from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    def run_branch(text=None, fail=False):
        try:
            if fail:
                raise RuntimeError("boom")
            text.upper()
            return "ok"
        except Exception:
            return "failed"

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(run_branch, text="a"),
            executor.submit(run_branch, fail=True),
            executor.submit(run_branch, text="c"),
        ]
        return [future.result() for future in futures]
