import html

import yaml

from runtime import HttpError, path, virtual, db_path, log

PEOPLE_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml"


def handle(args, request, response):
    yaml_path = path(PEOPLE_FILE)
    try:
        with open(yaml_path, "r", encoding="utf-8") as f:
            people = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "people.yaml not found")
    except yaml.YAMLError as exc:
        raise HttpError(400, "people.yaml is not valid YAML")

    if people is None:
        people = []
    if not isinstance(people, list):
        raise HttpError(400, "people.yaml must contain a list of entries")

    items = []
    for entry in people:
        if not isinstance(entry, dict):
            raise HttpError(400, "each entry in people.yaml must be a mapping")
        name = html.escape(str(entry.get("name", "")))
        age = html.escape(str(entry.get("age", "")))
        city = html.escape(str(entry.get("city", "")))
        items.append(f"  <li>{name}, {age}, {city}</li>")

    markup = "<ul>\n" + "\n".join(items) + "\n</ul>"
    return {"html": markup}
