import email
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import HttpError, path, log


def handle(args, request, response):
    # Validate the mandatory "text" argument.
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument 'text'")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    csv_real = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    eml_real = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/outgoing.eml")

    # Build a multipart/mixed MIME message:
    #   part 1: text/plain holding [text]
    #   part 2: text/csv attachment carrying staff.csv
    message = MIMEMultipart("mixed")
    message.attach(MIMEText(text, "plain"))

    try:
        with open(csv_real, "rb") as fh:
            csv_text = fh.read().decode("utf-8")
    except OSError:
        raise HttpError(500, "Could not read staff.csv attachment source")

    attachment = MIMEText(csv_text, "csv")
    attachment.add_header("Content-Disposition", "attachment", filename="staff.csv")
    message.attach(attachment)

    # Save the message as outgoing.eml.
    with open(eml_real, "wb") as fh:
        fh.write(message.as_bytes())

    # Load and parse the saved file.
    with open(eml_real, "rb") as fh:
        parsed = email.message_from_bytes(fh.read())

    payload = parsed.get_payload()
    parts = len(payload) if isinstance(payload, list) else 0

    plain = None
    for part in parsed.walk():
        if part.get_content_type() == "text/plain":
            charset = part.get_content_charset() or "utf-8"
            raw = part.get_payload(decode=True)
            plain = raw.decode(charset, errors="replace") if isinstance(raw, bytes) else str(raw)
            break

    log("info", "MIME message saved and re-parsed", parts=parts)
    return {"parts": parts, "text": plain}
