from io import BytesIO

from pypdf import PdfReader
from xhtml2pdf import pisa


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"
    pdf_buffer = BytesIO()
    result = pisa.CreatePDF(html, dest=pdf_buffer)
    if result.err:
        raise RuntimeError("Could not convert HTML to PDF")

    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
