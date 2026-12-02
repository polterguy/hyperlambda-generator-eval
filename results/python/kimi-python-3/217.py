import os
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "Missing or invalid mandatory argument: filename")

    directory = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    file_path = os.path.join(directory, filename)

    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except FileNotFoundError:
            pass

    return {"exists": os.path.exists(file_path)}
