from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if sentence is None:
        raise HttpError(400, "Missing mandatory argument: sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "Argument 'sentence' must be a string")

    counts = {}
    for word in sentence.split(" "):
        counts[word] = counts.get(word, 0) + 1

    return [{"word": word, "count": count} for word, count in counts.items()]
