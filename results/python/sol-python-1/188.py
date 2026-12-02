from html import escape
from xml.etree import ElementTree

from runtime import path


def handle(args, request, response):
    root = ElementTree.parse(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")
    ).getroot()

    rows = []
    for person in root.findall("person"):
        cells = "".join(
            f"<td>{escape(person.findtext(field, default=''))}</td>"
            for field in ("name", "age", "city")
        )
        rows.append(f"<tr>{cells}</tr>")

    return {"html": "<table>" + "".join(rows) + "</table>"}
