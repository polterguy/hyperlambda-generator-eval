from pathlib import Path

from markdownify import markdownify
from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    source = Path(path(f"{directory}/article.html"))
    destination = Path(path(f"{directory}/article.md"))

    destination.write_text(markdownify(source.read_text(encoding="utf-8")), encoding="utf-8")

    with destination.open(encoding="utf-8") as saved:
        return sum(1 for line in saved if line.strip())
