from pathlib import Path

from markdownify import markdownify
from runtime import path


def handle(args, request, response):
    source = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/article.html"))
    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/article.md"))

    markdown = markdownify(source.read_text(encoding="utf-8"))
    destination.write_text(markdown, encoding="utf-8")

    return sum(1 for line in destination.read_text(encoding="utf-8").splitlines() if line.strip())
