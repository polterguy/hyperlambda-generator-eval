from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    html = args.get("html")

    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' is required and must be a string.")
    if not isinstance(html, str):
        raise HttpError(400, "Argument 'html' is required and must be a string.")

    message = EmailMessage(policy=policy.SMTP)
    message.set_content(text)
    message.add_alternative(html, subtype="html")

    parsed = BytesParser(policy=policy.SMTP).parsebytes(message.as_bytes())
    return [part.get_content_type() for part in parsed.iter_parts()]
