from markdownify import markdownify

HTML = (
    "<ol><li>Unpack the archive</li><li>Run <code>setup</code></li>"
    "<li>Open the <a href='https://example.com/docs'>docs</a></li></ol>"
)


def handle(args, request, response):
    return markdownify(HTML).strip()
