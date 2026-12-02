from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")
    try:
        text_bytes = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "The 'text' argument must be valid Unicode.") from None

    with open(path(f"{WORKDIR}/staff.csv"), "rb") as source:
        csv_bytes = source.read()

    message = EmailMessage(policy=policy.SMTP)
    message.set_content(
        text_bytes,
        maintype="text",
        subtype="plain",
        cte="base64",
        params={"charset": "utf-8"},
    )
    message.add_attachment(
        csv_bytes,
        maintype="text",
        subtype="csv",
        filename="staff.csv",
    )

    outgoing = path(f"{WORKDIR}/outgoing.eml")
    with open(outgoing, "wb") as destination:
        destination.write(message.as_bytes())

    with open(outgoing, "rb") as saved:
        parsed = BytesParser(policy=policy.default).parse(saved)

    parts = list(parsed.iter_parts())
    plain = next(part for part in parts if part.get_content_type() == "text/plain")
    return {"parts": len(parts), "text": plain.get_content()}
