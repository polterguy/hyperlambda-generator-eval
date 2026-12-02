from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    words = sentence.split(" ")
    return " ".join(word[:1].upper() + word[1:] for word in words)
