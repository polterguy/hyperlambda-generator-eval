import os
from email.message import EmailMessage

from runtime import HttpError, path

ATTACHMENT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"
BODY_TEXT = "Monthly staff export attached."


def handle(args, request, response):
    real_path = path(ATTACHMENT_PATH)
    if not os.path.isfile(real_path):
        raise HttpError(404, f"Attachment file not found: {ATTACHMENT_PATH}")

    # Build a multipart/mixed entity: a text/plain body part plus the
    # staff.csv attachment part. set_content() creates the text/plain part;
    # add_attachment() converts the entity to multipart/mixed and appends
    # the attachment part.
    msg = EmailMessage()
    msg.set_content(BODY_TEXT)

    with open(real_path, "rb") as fh:
        data = fh.read()

    msg.add_attachment(
        data,
        maintype="text",
        subtype="csv",
        filename=os.path.basename(ATTACHMENT_PATH),
    )

    # Top-level Content-Type, e.g.
    # 'multipart/mixed; boundary="===============...=="'
    return {"type": str(msg["Content-Type"])}
