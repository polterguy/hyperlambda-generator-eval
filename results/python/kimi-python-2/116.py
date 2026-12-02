import re

from runtime import HttpError


def handle(args, request, response):
    sentence = args.get("sentence")
    if sentence is None:
        raise HttpError(400, "Missing mandatory argument: sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "Argument 'sentence' must be a string")

    return re.sub(r"(^|\s)(\S)", lambda m: m.group(1) + m.group(2).upper(), sentence)
