from email import policy
from email.parser import BytesParser

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"), "rb") as source:
        message = BytesParser(policy=policy.default).parse(source)

    subject = message["Subject"]
    sender = message["From"]
    return {
        "subject": str(subject) if subject is not None else None,
        "from": str(sender) if sender is not None else None,
        "parts": sum(1 for part in message.walk() if not part.is_multipart()),
    }
