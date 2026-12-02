from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    folder = args.get("folder")
    if (
        not isinstance(folder, str)
        or folder in ("", ".", "..")
        or any(char in folder for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "folder must be a single subfolder name")

    base = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    candidate = base / folder
    return {"exists": candidate.is_dir(follow_symlinks=False)}
