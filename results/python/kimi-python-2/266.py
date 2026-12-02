from urllib.parse import unquote

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "query" not in args:
        raise HttpError(400, "Missing mandatory argument: query")

    query = args["query"]
    if not isinstance(query, str):
        raise HttpError(400, "Argument 'query' must be a string")

    return unquote(query)
