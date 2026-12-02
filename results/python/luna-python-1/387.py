import time
from concurrent.futures import ThreadPoolExecutor


def handle(args, request, response):
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(time.sleep, 0.5) for _ in range(3)]
        for future in futures:
            future.result()
    elapsed_ms = (time.monotonic() - start) * 1000
    return {"parallel": elapsed_ms < 1200}
