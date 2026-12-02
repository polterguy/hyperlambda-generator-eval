from collections import Counter

from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence is required and must be a string.")

    counts = Counter(word for word in sentence.split(" ") if word)
    return [{"word": word, "count": count} for word, count in counts.items()]
