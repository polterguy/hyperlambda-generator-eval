from runtime import HttpError


def handle(args, request, response):
    if "sentence" not in args:
        raise HttpError(400, "Missing mandatory argument: sentence")

    sentence = args["sentence"]
    if not isinstance(sentence, str):
        raise HttpError(400, "Argument 'sentence' must be a string")

    return len(sentence.split(" "))
