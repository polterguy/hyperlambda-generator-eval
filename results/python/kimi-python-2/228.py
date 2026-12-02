from runtime import HttpError, path, virtual, db_path, log

import markdownify


def handle(args, request, response):
    html_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.html"
    md_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.md"

    html_real = path(html_virtual)
    md_real = path(md_virtual)

    try:
        with open(html_real, "r", encoding="utf-8") as f:
            html_content = f.read()
    except OSError as e:
        log("error", "Failed to read HTML file", error=str(e))
        raise HttpError(404, f"Could not read file: {html_virtual}")

    markdown_content = markdownify.markdownify(html_content, heading_style="ATX")

    try:
        with open(md_real, "w", encoding="utf-8") as f:
            f.write(markdown_content)
    except OSError as e:
        log("error", "Failed to write Markdown file", error=str(e))
        raise HttpError(500, f"Could not write file: {md_virtual}")

    with open(md_real, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    non_empty = sum(1 for line in lines if line.strip())

    return non_empty
