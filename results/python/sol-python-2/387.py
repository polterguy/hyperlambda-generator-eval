from concurrent.futures import ThreadPoolExecutor
from time import perf_counter_ns, sleep


def handle(args, request, response):
    with ThreadPoolExecutor(max_workers=3) as executor:
        start = perf_counter_ns()
        branches = [executor.submit(sleep, 0.5) for _ in range(3)]
        for branch in branches:
            branch.result()
        elapsed = perf_counter_ns() - start

    return {"parallel": elapsed < 1_200_000_000}
