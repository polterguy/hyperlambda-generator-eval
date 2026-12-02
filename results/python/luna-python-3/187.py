from pathlib import Path
from html import escape

import yaml
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml"))

    try:
        with file_path.open("r", encoding="utf-8") as file:
            people = yaml.safe_load(file)
    except (OSError, yaml.YAMLError) as exc:
        raise HttpError(500, "Could not read people.yaml") from exc

    if not isinstance(people, list):
        raise HttpError(500, "people.yaml must contain a list")

    items = []
    for person in people:
        if not isinstance(person, dict) or not all(
            key in person for key in ("name", "age", "city")
        ):
            raise HttpError(500, "Each entry must contain name, age, and city")
        text = ", ".join(str(person[key]) for key in ("name", "age", "city"))
        items.append(f"<li>{escape(text)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
