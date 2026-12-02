from html import escape

import yaml

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml"
    with open(path(filename), encoding="utf-8") as source:
        people = yaml.safe_load(source)

    items = []
    for person in people:
        text = ", ".join(str(person[key]) for key in ("name", "age", "city"))
        items.append(f"<li>{escape(text)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
