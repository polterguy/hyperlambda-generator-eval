from markdownify import markdownify

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    html = "<h1>Release notes</h1><p>Version <strong>2.4</strong> is out.</p>"
    markdown = markdownify(html).strip()
    return markdown
