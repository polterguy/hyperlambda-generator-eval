import os

from runtime import HttpError, path


def handle(args, request, response):
    filename = args.get("filename")
    if (
        not isinstance(filename, str)
        or not filename
        or filename in {".", ".."}
        or any(char in filename for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "filename must be a nonempty file name, not a path")

    target = os.path.join(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"),
        filename,
    )
    try:
        os.unlink(target)
    except FileNotFoundError:
        pass
    except IsADirectoryError:
        raise HttpError(400, "filename refers to a directory") from None
    except (ValueError, UnicodeError):
        raise HttpError(400, "filename is invalid") from None

    return {"exists": os.path.lexists(target)}
