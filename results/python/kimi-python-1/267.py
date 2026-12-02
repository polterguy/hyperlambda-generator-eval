def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]
    builder = []
    for index, word in enumerate(words):
        if index > 0:
            builder.append("-")
        builder.append(word)
    return "".join(builder)
