from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]

    builder = []
    for i, word in enumerate(words):
        if i > 0:
            builder.append("-")
        builder.append(word)

    return "".join(builder)
