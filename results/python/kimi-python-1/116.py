from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "sentence" not in args:
        raise HttpError(400, "Missing mandatory argument: sentence")

    sentence = args["sentence"]
    if not isinstance(sentence, str):
        raise HttpError(400, "Argument 'sentence' must be a string")

    return " ".join(
        word[:1].upper() + word[1:] if word else word
        for word in sentence.split(" ")
    )
