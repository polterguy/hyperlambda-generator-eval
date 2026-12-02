from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import HttpError, path


def handle(args, request, response):
    entity = MIMEMultipart("mixed")
    entity.attach(MIMEText("Monthly staff export attached.", "plain"))

    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"), "rb") as f:
            attachment = MIMEApplication(f.read(), _subtype="octet-stream")
    except OSError as exc:
        raise HttpError(404, "Attachment file not found") from exc

    attachment.add_header(
        "Content-Disposition", "attachment", filename="staff.csv"
    )
    entity.attach(attachment)

    # Force boundary generation before returning the top-level Content-Type.
    entity.as_string()
    return {"type": str(entity["Content-Type"])}
