from markdownify import markdownify

from runtime import HttpError, path, virtual, db_path, log

HTML = (
    "<ol><li>Unpack the archive</li><li>Run <code>setup</code></li>"
    "<li>Open the <a href='https://example.com/docs'>docs</a></li></ol>"
)


def handle(args, request, response):
    md = markdownify(HTML).strip()
    return md
