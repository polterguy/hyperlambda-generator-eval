from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.parser import Parser

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    html = args.get("html")
    if not isinstance(text, str):
        raise HttpError(400, "mandatory argument 'text' is missing or is not a string")
    if not isinstance(html, str):
        raise HttpError(400, "mandatory argument 'html' is missing or is not a string")

    # Build the multipart/alternative MIME message.
    message = MIMEMultipart("alternative")
    message.attach(MIMEText(text, "plain"))
    message.attach(MIMEText(html, "html"))

    # Parse the serialized message back.
    parsed = Parser().parsestr(message.as_string())

    # Collect the content types of the parts, in order.
    return [part.get_content_type() for part in parsed.get_payload()]
