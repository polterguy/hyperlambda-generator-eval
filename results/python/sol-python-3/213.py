from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    name = args.get("name")
    if (
        not isinstance(name, str)
        or not name
        or name in {".", ".."}
        or any(char in name for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "name must be a non-empty folder name")

    folder = Path(path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/io/{name}/"))
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        pass

    return {"exists": folder.is_dir()}
