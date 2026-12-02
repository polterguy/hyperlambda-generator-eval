import secrets

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    drawn = [secrets.randbelow(6) + 1 for _ in range(500)]
    return {
        "min": min(drawn),
        "max": max(drawn),
        "distinct": len(set(drawn)),
    }
