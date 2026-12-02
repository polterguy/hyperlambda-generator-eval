from runtime import HttpError, path, virtual, db_path, log
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape


def handle(args, request, response):
    xml_file = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")

    try:
        tree = ET.parse(xml_file)
    except FileNotFoundError:
        raise HttpError(404, "The file people.xml was not found")
    except ET.ParseError as exc:
        raise HttpError(400, f"The file people.xml is not valid XML: {exc}")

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
