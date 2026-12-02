def handle(args, request, response):
    words = ["alpha", "beta", "gamma"]
    builder = ""
    for word in words:
        if builder:
            builder += "-"
        builder += word
    return builder
