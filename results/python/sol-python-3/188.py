from html import escape
from xml.etree import ElementTree

from runtime import path


def handle(args, request, response):
    root = ElementTree.parse(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.xml")
    ).getroot()

    markup = ["<table>"]
    for person in root.findall("person"):
        markup.append("<tr>")
        for field in ("name", "age", "city"):
            value = escape(person.findtext(field, default=""))
            markup.append(f"<td>{value}</td>")
        markup.append("</tr>")
    markup.append("</table>")

    return {"html": "".join(markup)}
