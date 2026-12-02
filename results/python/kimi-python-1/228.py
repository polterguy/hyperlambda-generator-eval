from runtime import HttpError, path, virtual, db_path, log
from markdownify import markdownify as md


def handle(args, request, response):
    html_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.html"
    md_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.md"

    html_real = path(html_virtual)
    md_real = path(md_virtual)

    try:
        with open(html_real, "r", encoding="utf-8") as f:
            html_content = f.read()
    except FileNotFoundError:
        raise HttpError(404, "HTML file not found: " + html_virtual)

    markdown_content = md(html_content)

    with open(md_real, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    with open(md_real, "r", encoding="utf-8") as f:
        saved_content = f.read()

    non_empty_lines = sum(1 for line in saved_content.splitlines() if line.strip())

    return non_empty_lines
