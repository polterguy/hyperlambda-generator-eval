from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, "Missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Argument 'url' must be a non-empty string")

    # Strip the scheme and "://" if present.
    rest = url
    if "://" in rest:
        rest = rest.split("://", 1)[1]

    # The authority segment ends at the first '/', '?' or '#'.
    end = len(rest)
    for delimiter in "/?#":
        index = rest.find(delimiter)
        if index != -1 and index < end:
            end = index
    host = rest[:end]

    if not host:
        raise HttpError(400, "Could not extract a host from the given url")

    return host
