import io

from pypdf import PdfReader
from xhtml2pdf import pisa


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"
    pdf_buffer = io.BytesIO()
    result = pisa.CreatePDF(html, dest=pdf_buffer)
    if result.err:
        raise RuntimeError("Failed to convert HTML to PDF")

    reader = PdfReader(io.BytesIO(pdf_buffer.getvalue()))
    return "\n".join(page.extract_text() or "" for page in reader.pages)
