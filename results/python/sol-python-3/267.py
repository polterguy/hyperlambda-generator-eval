from io import StringIO


def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]
    with StringIO() as builder:
        for index, word in enumerate(words):
            if index:
                builder.write("-")
            builder.write(word)
        return builder.getvalue()
