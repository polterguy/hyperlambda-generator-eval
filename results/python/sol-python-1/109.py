from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence is required and must be a string.")
    return len(sentence.split(" "))
