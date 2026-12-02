from markdownify import markdownify


def handle(args, request, response):
    html = (
        "<ol><li>Unpack the archive</li><li>Run <code>setup</code></li>"
        "<li>Open the <a href='https://example.com/docs'>docs</a></li></ol>"
    )
    return markdownify(html).strip()
