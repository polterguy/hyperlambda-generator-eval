import secrets

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    draws = [secrets.randbelow(6) + 1 for _ in range(500)]
    return {
        "min": min(draws),
        "max": max(draws),
        "distinct": len(set(draws)),
    }
