from io import BytesIO

from pypdf import PdfReader
from xhtml2pdf import pisa


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"
    pdf = BytesIO()
    result = pisa.CreatePDF(html, dest=pdf)
    if result.err:
        raise RuntimeError("HTML-to-PDF conversion failed")

    pdf.seek(0)
    return "\n".join(page.extract_text().rstrip("\n") for page in PdfReader(pdf).pages)
