def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]
    builder = []
    for word in words:
        if builder:
            builder.append("-")
        builder.append(word)
    return "".join(builder)
