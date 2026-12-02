from runtime import HttpError


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str):
        raise HttpError(400, "filename is required and must be a string")

    return {
        "is_report": filename.startswith("report-"),
        "is_pdf": filename.endswith(".pdf"),
        "has_year": "2026" in filename,
    }
