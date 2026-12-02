import threading
import time

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    def branch():
        time.sleep(0.5)

    start = time.perf_counter()
    threads = [threading.Thread(target=branch) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed_ms = (time.perf_counter() - start) * 1000

    log("info", "parallel branches completed", elapsed_ms=elapsed_ms)

    return {"parallel": elapsed_ms < 1200}
