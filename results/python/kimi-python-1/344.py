from runtime import HttpError, path, virtual, db_path, log
import email
from email import policy


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")

    try:
        with open(real_path, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
    except FileNotFoundError:
        raise HttpError(404, "message file not found")
    except Exception as exc:
        raise HttpError(400, f"could not parse message: {exc}")

    subject = msg.get("Subject")
    sender = msg.get("From")

    if msg.is_multipart():
        parts = len(msg.get_payload())
    else:
        parts = 1

    return {
        "subject": str(subject) if subject is not None else None,
        "from": str(sender) if sender is not None else None,
        "parts": parts,
    }
