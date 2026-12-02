from urllib.parse import unquote_plus

from runtime import HttpError


def handle(args, request, response):
    query = args.get("query")
    if query is None:
        raise HttpError(400, 'Missing mandatory argument: "query"')
    if not isinstance(query, str):
        raise HttpError(400, 'Argument "query" must be a string')
    return unquote_plus(query)
