from markdownify import markdownify


def handle(args, request, response):
    return markdownify(
        "<h1>Release notes</h1><p>Version <strong>2.4</strong> is out.</p>",
        heading_style="ATX",
    ).strip()
