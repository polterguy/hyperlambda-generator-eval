import os
import stat

from runtime import HttpError, path


def handle(args, request, response):
    filename = args.get("filename")
    if (
        not isinstance(filename, str)
        or not filename
        or filename in {".", ".."}
        or any(char in filename for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "filename must be a single file name")

    directory = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    try:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    except FileNotFoundError:
        return {"exists": False}

    try:
        try:
            os.unlink(filename, dir_fd=fd)
        except FileNotFoundError:
            pass
        except IsADirectoryError:
            raise HttpError(400, "filename must refer to a file, not a directory")

        try:
            entry = os.stat(filename, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            return {"exists": False}
        return {"exists": not stat.S_ISDIR(entry.st_mode)}
    finally:
        os.close(fd)
