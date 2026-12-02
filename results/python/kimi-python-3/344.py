from email import policy
from email.parser import BytesParser

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")

    try:
        with open(file_path, "rb") as f:
            message = BytesParser(policy=policy.default).parse(f)
    except FileNotFoundError:
        raise HttpError(404, "Message file not found")
    except OSError as exc:
        raise HttpError(500, f"Could not read message file: {exc}")

    subject = message.get("Subject")
    from_header = message.get("From")

    if message.is_multipart():
        parts = len(message.get_payload())
    else:
        parts = 1

    return {
        "subject": str(subject) if subject is not None else None,
        "from": str(from_header) if from_header is not None else None,
        "parts": parts,
    }
