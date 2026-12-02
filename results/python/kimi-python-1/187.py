import html

import yaml

from runtime import path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml")

    with open(real_path, "r", encoding="utf-8") as f:
        entries = yaml.safe_load(f)

    items = []
    for entry in entries or []:
        text = "{}, {}, {}".format(entry["name"], entry["age"], entry["city"])
        items.append("<li>{}</li>".format(html.escape(text)))

    return {"html": "<ul>" + "".join(items) + "</ul>"}
