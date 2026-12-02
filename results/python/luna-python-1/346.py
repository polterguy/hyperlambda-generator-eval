from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError


def handle(args, request, response):
    for name in ("text", "html"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f'"{name}" must be a string')

    message = EmailMessage()
    message.set_content(args["text"], subtype="plain")
    message.add_alternative(args["html"], subtype="html")

    parsed = BytesParser(policy=policy.default).parsebytes(message.as_bytes())
    return [part.get_content_type() for part in parsed.iter_parts()]
