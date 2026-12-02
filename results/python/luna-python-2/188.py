from xml.etree import ElementTree as ET
from html import escape

from runtime import path


def handle(args, request, response):
    root = ET.parse(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")).getroot()
    rows = []
    for person in root.findall("person"):
        cells = []
        for field in ("name", "age", "city"):
            value = person.findtext(field, default="")
            cells.append(f"<td>{escape(value)}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return {"html": "<table>" + "".join(rows) + "</table>"}
