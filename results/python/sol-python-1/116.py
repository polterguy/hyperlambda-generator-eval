import re

from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    return re.sub(r"\S+", lambda match: match[0][0].upper() + match[0][1:], sentence)
