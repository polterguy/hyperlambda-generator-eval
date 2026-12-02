from runtime import HttpError, path, virtual, db_path, log
import xml.etree.ElementTree as ET
from html import escape


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")

    try:
        tree = ET.parse(real_path)
    except FileNotFoundError:
        raise HttpError(404, "The file people.xml was not found")
    except ET.ParseError as e:
        raise HttpError(400, f"Invalid XML file: {e}")

    root = tree.getroot()

    rows = []
    for person in root.findall("person"):
        name = person.findtext("name") or ""
        age = person.findtext("age") or ""
        city = person.findtext("city") or ""
        rows.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                escape(name), escape(age), escape(city)
            )
        )

    html = "<table>" + "".join(rows) + "</table>"

    return {"html": html}
