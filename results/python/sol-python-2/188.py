from html import escape
from xml.etree import ElementTree

from runtime import path


def handle(args, request, response):
    root = ElementTree.parse(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")
    ).getroot()

    parts = ["<table>"]
    for person in root.findall("person"):
        parts.append("<tr>")
        for field in ("name", "age", "city"):
            value = person.findtext(field, default="")
            parts.append(f"<td>{escape(value)}</td>")
        parts.append("</tr>")
    parts.append("</table>")

    return {"html": "".join(parts)}
