from markdownify import markdownify

HTML = "<h1>Release notes</h1><p>Version <strong>2.4</strong> is out.</p>"


def handle(args, request, response):
    return markdownify(HTML).strip()
