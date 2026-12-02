from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "sentence" not in args:
        raise HttpError(400, "missing mandatory argument: sentence")

    sentence = args["sentence"]
    if not isinstance(sentence, str):
        raise HttpError(400, "argument 'sentence' must be a string")

    counts = {}
    order = []
    for word in sentence.split(" "):
        if word not in counts:
            counts[word] = 0
            order.append(word)
        counts[word] += 1

    return [{"word": word, "count": counts[word]} for word in order]
