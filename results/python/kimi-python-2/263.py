from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = args.get("filename")
    if filename is None:
        raise HttpError(400, "Missing mandatory argument: filename")
    if not isinstance(filename, str):
        raise HttpError(400, "Argument 'filename' must be a string")

    return {
        "is_report": filename.startswith("report-"),
        "is_pdf": filename.endswith(".pdf"),
        "has_year": "2026" in filename,
    }
