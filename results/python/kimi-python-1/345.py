import csv
import email
import io
from email import policy

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")

    try:
        with open(real_path, "rb") as f:
            message = email.message_from_binary_file(f, policy=policy.default)
    except OSError as exc:
        raise HttpError(400, f"Unable to read the message file: {exc}")

    csv_content = None
    for part in message.walk():
        if part.get_content_type() == "text/csv":
            csv_content = part.get_content()
            break

    if csv_content is None:
        raise HttpError(400, "The message contains no part with content type text/csv")

    if isinstance(csv_content, bytes):
        csv_text = csv_content.decode("utf-8", errors="replace")
    else:
        csv_text = csv_content

    reader = csv.DictReader(io.StringIO(csv_text))
    objects = [dict(row) for row in reader]

    return objects
