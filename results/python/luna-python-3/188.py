```python
import html
import xml.etree.ElementTree as ET

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        root = ET.parse(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")).getroot()
    except (OSError, ET.ParseError) as exc:
        raise HttpError(500, "Unable to read people XML file") from exc

    rows = []
    for person in root.findall("person"):
        cells = []
        for field in ("name", "age", "city"):
            value = person.findtext(field) or ""
            cells.append(f"<td>{html.escape(value)}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return {"html": "<table>" + "".join(rows) + "</table>"}
