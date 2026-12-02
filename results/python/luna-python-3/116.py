import re

from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    return re.sub(r"\S+", lambda match: match.group(0)[0].upper() + match.group(0)[1:], sentence)
