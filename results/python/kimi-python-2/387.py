import threading
import time

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    def branch():
        time.sleep(0.5)

    start = time.monotonic()
    threads = [threading.Thread(target=branch) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed_ms = (time.monotonic() - start) * 1000

    log("info", "parallel branches finished", elapsed_ms=elapsed_ms)

    return {"parallel": elapsed_ms < 1200}
