import threading
import time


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

    return {"parallel": elapsed_ms < 1200}
