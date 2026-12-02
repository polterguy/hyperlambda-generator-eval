import errno
import stat
from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    name = args.get("name")
    if (
        not isinstance(name, str)
        or not name
        or name in (".", "..")
        or any(char in name for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "name must be a non-empty folder name, not a path")

    base = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io"))
    base.mkdir(parents=True, exist_ok=True)
    folder = base / name

    try:
        folder.mkdir()
    except FileExistsError:
        pass
    except UnicodeError:
        raise HttpError(400, "name contains invalid characters") from None
    except OSError as exc:
        if exc.errno == errno.ENAMETOOLONG:
            raise HttpError(400, "name is too long") from None
        raise

    try:
        return {"exists": stat.S_ISDIR(folder.lstat().st_mode)}
    except FileNotFoundError:
        return {"exists": False}
