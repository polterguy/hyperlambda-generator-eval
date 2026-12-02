from email import policy
from email.parser import BytesParser

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"
    with open(path(filename), "rb") as source:
        message = BytesParser(policy=policy.default).parse(source)

    def count_parts(part):
        if part.get_content_maintype() == "multipart" and part.is_multipart():
            return sum(count_parts(child) for child in part.iter_parts())
        return 1

    subject = message.get("Subject")
    sender = message.get("From")
    return {
        "subject": str(subject) if subject is not None else None,
        "from": str(sender) if sender is not None else None,
        "parts": count_parts(message),
    }
