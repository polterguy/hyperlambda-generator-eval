from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    sentence = args.get("sentence")
    if sentence is None:
        raise HttpError(400, "Missing mandatory argument: sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "Argument 'sentence' must be a string")

    result = []
    word_start = True
    for ch in sentence:
        if ch.isspace():
            word_start = True
            result.append(ch)
        elif word_start:
            result.append(ch.upper())
            word_start = False
        else:
            result.append(ch)

    return "".join(result)
