from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    counts = {}
    for word in sentence.split():
        counts[word] = counts.get(word, 0) + 1

    return [{"word": word, "count": count} for word, count in counts.items()]
