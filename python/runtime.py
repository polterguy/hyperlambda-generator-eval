"""The small runtime every generated Python answer may import: errors with an HTTP status, the mapping from the
virtual paths the test prompts use ("/modules/...") to the real Magic files folder, SQLite database files, and log
entries. It plays the part Magic plays for Hyperlambda, and nothing more."""
import os

# The backend's files folder on disk, set by pyjudge.py (PY_FILES).
FILES = os.environ["PYEVAL_FILES"]
LOGS = []


class HttpError(Exception):
    """Fails the request with this HTTP status; the message is visible to the caller when public is True."""

    def __init__(self, status, message, public=True):
        super().__init__(message)
        self.status = int(status)
        self.message = str(message)
        self.public = public


def path(virtual):
    """The real path on disk of a virtual path such as "/modules/fine-tune-hyperlambda/generator-eval/workdir/a.txt"."""
    return os.path.join(FILES, str(virtual).lstrip("/"))


def virtual(real):
    """The virtual form of a real path below the files folder, keeping a trailing slash."""
    real = str(real)
    rel = os.path.relpath(real, FILES).replace(os.sep, "/")
    out = "/" + rel
    if real.endswith(("/", os.sep)) and not out.endswith("/"):
        out += "/"
    return out


def db_path(name):
    """The SQLite file of the database with this name."""
    return os.path.join(FILES, "data", "%s.db" % name)


def log(level, message, **arguments):
    """Writes a log entry; level is "info", "error" or "debug"."""
    LOGS.append({"level": str(level).lower(), "message": str(message),
                 "args": {k: str(v) for k, v in arguments.items()}})
