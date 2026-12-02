import re

from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    return re.sub(r"(?<!\S)\S", lambda match: match[0].upper(), sentence)
