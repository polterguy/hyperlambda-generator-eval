import html
import yaml

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            people = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "The file people.yaml was not found.")
    except yaml.YAMLError:
        raise HttpError(400, "The file people.yaml contains invalid YAML.")

    if people is None:
        people = []
    if not isinstance(people, list):
        raise HttpError(400, "The file people.yaml does not contain a list of entries.")

    items = []
    for person in people:
        text = "{}, {}, {}".format(person["name"], person["age"], person["city"])
        items.append("<li>{}</li>".format(html.escape(text)))

    markup = "<ul>{}</ul>".format("".join(items))

    return {"html": markup}
