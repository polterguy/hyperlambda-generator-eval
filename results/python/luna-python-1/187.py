from runtime import HttpError, path
import html
import yaml


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml")
    with open(file_path, "r", encoding="utf-8") as file:
        people = yaml.safe_load(file)

    if not isinstance(people, list):
        raise HttpError(400, "The YAML file must contain a list of people.")

    items = []
    for person in people:
        if not isinstance(person, dict) or not all(key in person for key in ("name", "age", "city")):
            raise HttpError(400, "Each entry must include name, age, and city.")
        text = ", ".join(str(person[key]) for key in ("name", "age", "city"))
        items.append(f"<li>{html.escape(text)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
