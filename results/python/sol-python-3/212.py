from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    folder = args.get("folder")
    if (
        not isinstance(folder, str)
        or not folder
        or folder in {".", ".."}
        or any(char in folder for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "folder must be a single subfolder name")

    root = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")).resolve()
    try:
        target = (root / folder).resolve()
        return {"exists": target != root and target.is_relative_to(root) and target.is_dir()}
    except (OSError, RuntimeError, UnicodeError):
        return {"exists": False}
