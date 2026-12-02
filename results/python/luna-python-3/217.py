import os

from runtime import HttpError, path


def handle(args, request, response):
    filename = args.get("filename")
    if (
        not isinstance(filename, str)
        or not filename
        or filename in (".", "..")
        or "/" in filename
        or "\\" in filename
        or "\0" in filename
    ):
        raise HttpError(400, "filename must be the name of a file")

    file_path = os.path.join(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"),
        filename,
    )

    if os.path.lexists(file_path):
        if os.path.isdir(file_path) and not os.path.islink(file_path):
            raise HttpError(400, "filename must refer to a file")
        os.unlink(file_path)

    return {"exists": os.path.lexists(file_path)}
