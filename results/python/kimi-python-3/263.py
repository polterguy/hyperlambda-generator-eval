from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = args.get("filename")
    if filename is None or not isinstance(filename, str):
        raise HttpError(400, "Argument 'filename' is mandatory and must be a string")

    return {
        "is_report": filename.startswith("report-"),
        "is_pdf": filename.endswith(".pdf"),
        "has_year": "2026" in filename,
    }
