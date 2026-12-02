from html import escape
import xml.etree.ElementTree as ET

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")
    try:
        root = ET.parse(file_path).getroot()
    except (OSError, ET.ParseError) as exc:
        raise HttpError(500, "Could not read people.xml") from exc

    rows = []
    for person in root.findall("person"):
        cells = []
        for field in ("name", "age", "city"):
            element = person.find(field)
            cells.append(f"<td>{escape(element.text or '') if element is not None else ''}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return {"html": "<table>" + "".join(rows) + "</table>"}
