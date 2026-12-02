import os
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError, path, virtual, db_path, log

CSV_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"
EML_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/outgoing.eml"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Mandatory argument 'text' is missing or is not a string.")

    csv_real = path(CSV_VIRTUAL_PATH)
    if not os.path.isfile(csv_real):
        log("error", "CSV file not found", file=CSV_VIRTUAL_PATH)
        raise HttpError(500, f"Required file not found: {CSV_VIRTUAL_PATH}")

    # Build the multipart/mixed message.
    message = EmailMessage()
    message["Subject"] = "staff.csv"
    message.make_mixed()

    plain_part = EmailMessage()
    plain_part.set_content(text, subtype="plain")
    message.attach(plain_part)

    with open(csv_real, "rb") as fh:
        csv_bytes = fh.read()
    message.add_attachment(
        csv_bytes,
        maintype="text",
        subtype="csv",
        filename="staff.csv",
    )

    # Save the message.
    eml_real = path(EML_VIRTUAL_PATH)
    os.makedirs(os.path.dirname(eml_real), exist_ok=True)
    with open(eml_real, "wb") as fh:
        fh.write(message.as_bytes())

    # Load and parse the saved file.
    with open(eml_real, "rb") as fh:
        parsed = BytesParser(policy=policy.default).parse(fh)

    payload = parsed.get_payload()
    parts_count = len(payload) if isinstance(payload, list) else 0

    plain_content = None
    for part in parsed.walk():
        if part.get_content_type() == "text/plain":
            plain_content = part.get_content()
            break

    # set_content() appends a trailing newline; undo that for a clean round trip.
    if (
        plain_content is not None
        and plain_content != text
        and plain_content.endswith("\n")
        and plain_content[:-1] == text
    ):
        plain_content = plain_content[:-1]

    log("info", "MIME message created and parsed",
        output=EML_VIRTUAL_PATH, parts=parts_count)

    return {"parts": parts_count, "text": plain_content}
