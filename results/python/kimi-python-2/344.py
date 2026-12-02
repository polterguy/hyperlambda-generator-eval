import email
from email import policy

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")
    try:
        with open(real_path, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
    except FileNotFoundError:
        raise HttpError(404, "Message file not found")

    subject = msg["Subject"]
    from_header = msg["From"]

    if msg.is_multipart():
        parts = len(msg.get_payload())
    else:
        parts = 1

    return {
        "subject": None if subject is None else str(subject),
        "from": None if from_header is None else str(from_header),
        "parts": parts,
    }
