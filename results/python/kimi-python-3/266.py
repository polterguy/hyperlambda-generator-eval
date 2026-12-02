from urllib.parse import unquote

from runtime import HttpError


def handle(args, request, response):
    if "query" not in args:
        raise HttpError(400, "Missing mandatory argument: query")

    query = args["query"]
    if not isinstance(query, str):
        raise HttpError(400, "Argument 'query' must be a string")

    return unquote(query)
