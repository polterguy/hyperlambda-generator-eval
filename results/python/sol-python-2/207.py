from secrets import randbelow


def handle(args, request, response):
    drawn = {randbelow(6) + 1 for _ in range(500)}
    return {"min": min(drawn), "max": max(drawn), "distinct": len(drawn)}
