from markdownify import markdownify as md

HTML = ("<ol><li>Unpack the archive</li><li>Run <code>setup</code></li>"
        "<li>Open the <a href='https://example.com/docs'>docs</a></li></ol>")


def handle(args, request, response):
    html = HTML
    if isinstance(args, dict) and isinstance(args.get("html"), str):
        html = args["html"]
    return md(html).strip()
