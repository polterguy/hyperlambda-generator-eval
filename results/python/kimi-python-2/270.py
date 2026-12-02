import io

from pypdf import PdfReader
from xhtml2pdf import pisa


def handle(args, request, response):
    html = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"

    # Convert the HTML to a PDF in memory
    pdf_buffer = io.BytesIO()
    result = pisa.CreatePDF(io.StringIO(html), dest=pdf_buffer)
    if result.err:
        raise RuntimeError("HTML to PDF conversion failed")

    # Extract the text from the generated PDF
    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    text = "\n".join(page.extract_text() for page in reader.pages)

    return text.strip()
