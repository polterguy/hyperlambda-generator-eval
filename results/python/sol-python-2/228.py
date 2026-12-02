from pathlib import Path

from markdownify import markdownify
from runtime import path


def handle(args, request, response):
    workdir = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    source = Path(path(f"{workdir}/article.html"))
    destination = Path(path(f"{workdir}/article.md"))

    markdown = markdownify(source.read_text(encoding="utf-8"))
    destination.write_text(markdown, encoding="utf-8")

    with destination.open(encoding="utf-8") as saved:
        return sum(1 for line in saved if line.strip())
