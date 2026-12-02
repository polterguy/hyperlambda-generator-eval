import email
from email import policy
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import HttpError, path

CSV_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"
OUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/outgoing.eml"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Missing or invalid mandatory argument: text")

    with open(path(CSV_FILE), "r", encoding="utf-8") as f:
        csv_data = f.read()

    msg = MIMEMultipart("mixed")
    msg.attach(MIMEText(text, "plain"))

    csv_part = MIMEText(csv_data, "csv")
    csv_part.add_header("Content-Disposition", "attachment", filename="staff.csv")
    msg.attach(csv_part)

    with open(path(OUT_FILE), "w", encoding="utf-8") as f:
        f.write(msg.as_string())

    with open(path(OUT_FILE), "rb") as f:
        parsed = email.message_from_binary_file(f, policy=policy.default)

    parts = 0
    plain_content = None
    for part in parsed.walk():
        if part.get_content_maintype() == "multipart":
            continue
        parts += 1
        if part.get_content_type() == "text/plain":
            plain_content = part.get_content()

    return {"parts": parts, "text": plain_content}
