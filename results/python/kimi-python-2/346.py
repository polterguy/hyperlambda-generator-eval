from email import message_from_bytes
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.policy import default

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    html = args.get("html")
    if not isinstance(text, str):
        raise HttpError(400, "argument 'text' is mandatory and must be a string")
    if not isinstance(html, str):
        raise HttpError(400, "argument 'html' is mandatory and must be a string")

    message = MIMEMultipart("alternative")
    message.attach(MIMEText(text, "plain"))
    message.attach(MIMEText(html, "html"))

    parsed = message_from_bytes(message.as_bytes(), policy=default)
    return [part.get_content_type() for part in parsed.get_parts()]
