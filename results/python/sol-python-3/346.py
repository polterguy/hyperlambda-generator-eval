from email import policy
from email.message import MIMEPart
from email.parser import BytesParser

from runtime import HttpError


def handle(args, request, response):
    for name in ("text", "html"):
        if not isinstance(args.get(name), str):
            raise HttpError(400, f"'{name}' must be a string.")

    message = MIMEPart(policy=policy.SMTP)
    message.make_alternative()
    try:
        message.add_alternative(args["text"], subtype="plain", charset="utf-8")
        message.add_alternative(args["html"], subtype="html", charset="utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "'text' and 'html' must be valid Unicode strings.") from None

    parsed = BytesParser(policy=policy.default).parsebytes(message.as_bytes())
    return [part.get_content_type() for part in parsed.iter_parts()]
