import io

from xhtml2pdf import pisa
from pypdf import PdfReader

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"

    pdf_buffer = io.BytesIO()
    result = pisa.CreatePDF(io.StringIO(html), dest=pdf_buffer)
    if result.err:
        log("error", "HTML to PDF conversion failed")
        raise HttpError(500, "Failed to convert HTML to PDF")

    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

    return text.strip()
