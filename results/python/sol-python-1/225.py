from markdownify import markdownify


def handle(args, request, response):
    html = "<h1>Release notes</h1><p>Version <strong>2.4</strong> is out.</p>"
    return markdownify(html, heading_style="ATX").strip()
