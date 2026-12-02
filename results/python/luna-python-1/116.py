from runtime import HttpError
import re


def handle(args, request, response):
    sentence = args.get("sentence")
    if not isinstance(sentence, str):
        raise HttpError(400, "sentence must be a string")

    return re.sub(r"\b\w", lambda match: match.group(0).upper(), sentence)
