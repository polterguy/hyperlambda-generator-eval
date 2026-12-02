from concurrent.futures import ThreadPoolExecutor
from time import monotonic_ns, sleep


def handle(args, request, response):
    with ThreadPoolExecutor(max_workers=3) as executor:
        start = monotonic_ns()
        branches = [executor.submit(sleep, 0.5) for _ in range(3)]
        for branch in branches:
            branch.result()
        elapsed = monotonic_ns() - start

    return {"parallel": elapsed < 1_200_000_000}
