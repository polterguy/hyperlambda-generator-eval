from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "Missing or invalid mandatory argument: sentence")

    if sentence == "":
        return []

    counts = {}
    for word in sentence.split(" "):
        counts[word] = counts.get(word, 0) + 1

    return [{"word": word, "count": count} for word, count in counts.items()]
