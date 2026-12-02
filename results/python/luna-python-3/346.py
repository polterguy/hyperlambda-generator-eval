from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    html = args.get("html")

    if not isinstance(text, str):
        raise HttpError(400, "Missing or invalid argument: text")
    if not isinstance(html, str):
        raise HttpError(400, "Missing or invalid argument: html")

    message = EmailMessage()
    message.set_content(text)
    message.add_alternative(html, subtype="html")

    parsed = BytesParser(policy=policy.default).parsebytes(message.as_bytes())
    return [part.get_content_type() for part in parsed.iter_parts()]
