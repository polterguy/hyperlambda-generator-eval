import html
import yaml

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.yaml")

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            people = yaml.safe_load(file)
    except (OSError, yaml.YAMLError) as exc:
        raise HttpError(500, "Could not read people data") from exc

    if not isinstance(people, list):
        raise HttpError(400, "People data must be a list")

    items = []
    for person in people:
        if not isinstance(person, dict) or not all(
            key in person for key in ("name", "age", "city")
        ):
            raise HttpError(400, "Each person must have a name, age, and city")

        text = ", ".join(
            html.escape(str(person[key]), quote=True)
            for key in ("name", "age", "city")
        )
        items.append(f"<li>{text}</li>")

    return {"html": f"<ul>{''.join(items)}</ul>"}
