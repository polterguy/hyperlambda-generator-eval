from urllib.parse import unquote_plus

from runtime import HttpError


def handle(args, request, response):
    query = args.get("query")
    if not isinstance(query, str):
        raise HttpError(400, "Missing or invalid query")
    return unquote_plus(query)
