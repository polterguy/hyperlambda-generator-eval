from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]

    parts = []
    for i, word in enumerate(words):
        if i > 0:
            parts.append("-")
        parts.append(word)

    return "".join(parts)
