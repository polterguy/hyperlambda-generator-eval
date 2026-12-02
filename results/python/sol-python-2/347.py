from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")
    try:
        text_bytes = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "text must contain valid Unicode") from None

    message = EmailMessage(policy=policy.SMTP)
    message.make_mixed()

    plain = EmailMessage(policy=policy.SMTP)
    plain.set_content(
        text_bytes,
        maintype="text",
        subtype="plain",
        cte="base64",
        params={"charset": "utf-8"},
    )
    message.attach(plain)

    message.add_attachment(
        Path(path(f"{WORKDIR}/staff.csv")).read_bytes(),
        maintype="text",
        subtype="csv",
        filename="staff.csv",
        cte="base64",
    )

    outgoing = Path(path(f"{WORKDIR}/outgoing.eml"))
    outgoing.write_bytes(message.as_bytes())

    with outgoing.open("rb") as saved:
        parsed = BytesParser(policy=policy.default).parse(saved)

    parts = list(parsed.iter_parts())
    plain_part = next(part for part in parts if part.get_content_type() == "text/plain")
    return {"parts": len(parts), "text": plain_part.get_content()}
