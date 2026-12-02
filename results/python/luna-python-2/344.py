from email import policy
from email.parser import BytesParser

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"), "rb") as f:
            message = BytesParser(policy=policy.default).parse(f)
    except OSError as exc:
        raise HttpError(500, "Unable to load email message") from exc

    return {
        "subject": str(message.get("Subject", "")),
        "from": str(message.get("From", "")),
        "parts": sum(1 for _ in message.walk()),
    }
