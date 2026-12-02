from urllib.parse import unquote

from runtime import HttpError


def handle(args, request, response):
    query = args.get("query")
    if not isinstance(query, str):
        raise HttpError(400, "query is required and must be a string")
    return unquote(query)
