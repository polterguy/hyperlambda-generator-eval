from pathlib import Path

from markdownify import markdownify
from runtime import path


def handle(args, request, response):
    html_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/article.html"))
    markdown_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/article.md"))

    html = html_path.read_text(encoding="utf-8")
    markdown = markdownify(html)
    markdown_path.write_text(markdown, encoding="utf-8")

    return sum(1 for line in markdown_path.read_text(encoding="utf-8").splitlines() if line.strip())
