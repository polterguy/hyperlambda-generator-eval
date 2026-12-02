from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    html = args.get("html")

    if not isinstance(text, str):
        raise HttpError(400, 'missing or invalid mandatory argument: "text" must be a string')
    if not isinstance(html, str):
        raise HttpError(400, 'missing or invalid mandatory argument: "html" must be a string')

    # Build a multipart/alternative message: text/plain part first, text/html second.
    msg = EmailMessage()
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")

    # Serialize and parse the message back.
    raw = msg.as_bytes()
    parsed = BytesParser(policy=policy.default).parsebytes(raw)

    # Return the content types of the parts, in order.
    return [part.get_content_type() for part in parsed.iter_parts()]
