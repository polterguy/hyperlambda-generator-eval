from io import BytesIO, StringIO

from pypdf import PdfReader
from runtime import HttpError, path, virtual, db_path, log
from xhtml2pdf import pisa


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"

    pdf_buffer = BytesIO()
    result = pisa.CreatePDF(StringIO(html), dest=pdf_buffer)
    if result.err:
        raise HttpError(500, "Could not convert HTML to PDF")

    reader = PdfReader(BytesIO(pdf_buffer.getvalue()))
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
