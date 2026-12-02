from markdownify import markdownify as md


def handle(args, request, response):
    html = "<h1>Release notes</h1><p>Version <strong>2.4</strong> is out.</p>"
    return md(html).strip()
