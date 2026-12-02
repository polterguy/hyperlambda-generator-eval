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
    except FileNotFoundError:
        raise HttpError(404, "Message file not found")
    except Exception as exc:
        log("error", "Failed to parse email message", error=str(exc))
        raise HttpError(400, "Failed to parse email message")

    csv_text = None
    for part in message.walk():
        if part.get_content_type() == "text/csv":
            payload = part.get_content()
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8-sig")
            csv_text = payload
            break

    if csv_text is None:
        raise HttpError(400, "No part with content type text/csv found in the message")

    csv_text = csv_text.lstrip("\ufeff")

    reader = csv.DictReader(io.StringIO(csv_text))
    return [dict(row) for row in reader]
