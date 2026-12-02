import time
from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=3) as executor:
        branches = [executor.submit(time.sleep, 0.5) for _ in range(3)]
        for branch in branches:
            branch.result()
    return {"parallel": (time.monotonic() - start) < 1.2}
