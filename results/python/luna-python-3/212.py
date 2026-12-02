from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    folder = args.get("folder")
    if not isinstance(folder, str) or not folder:
        raise HttpError(400, "A non-empty string 'folder' is required.")

    if folder in {".", ".."} or "/" in folder or "\\" in folder:
        raise HttpError(400, "'folder' must be a subfolder name.")

    directory = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    return {"exists": (directory / folder).is_dir()}
