import html
import xml.etree.ElementTree as ET

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    xml_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")

    try:
        tree = ET.parse(xml_path)
    except FileNotFoundError:
        raise HttpError(404, "The file people.xml was not found")
    except ET.ParseError as exc:
        raise HttpError(400, f"The file people.xml contains invalid XML: {exc}")

    root = tree.getroot()

    rows = []
    for person in root.findall("person"):
        name = html.escape((person.findtext("name") or "").strip())
        age = html.escape((person.findtext("age") or "").strip())
        city = html.escape((person.findtext("city") or "").strip())
        rows.append(f"<tr><td>{name}</td><td>{age}</td><td>{city}</td></tr>")

    markup = (
        "<table>"
        "<thead><tr><th>Name</th><th>Age</th><th>City</th></tr></thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody>"
        "</table>"
    )

    return {"html": markup}
