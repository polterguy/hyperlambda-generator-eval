from email import policy
from email.parser import BytesParser

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"), "rb") as f:
        message = BytesParser(policy=policy.default).parse(f)

    return {
        "subject": message.get("Subject"),
        "from": message.get("From"),
        "parts": sum(1 for _ in message.walk()),
    }
