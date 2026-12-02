import time
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(time.sleep, 0.5) for _ in range(3)]
        for future in futures:
            future.result()
    return {"parallel": (time.monotonic() - start) < 1.2}
