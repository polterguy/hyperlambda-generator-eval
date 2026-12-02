import io

from runtime import HttpError, path, virtual, db_path, log
from xhtml2pdf import pisa
from pypdf import PdfReader

HTML_SOURCE = "<html><body><h1>Invoice 42</h1><p>Total due 99 EUR</p></body></html>"


def handle(args, request, response):
    # Convert the HTML to a PDF document in memory.
    pdf_buffer = io.BytesIO()
    result = pisa.CreatePDF(io.StringIO(HTML_SOURCE), dest=pdf_buffer)
    if result.err:
        log("error", "HTML to PDF conversion failed", errors=result.err)
        raise HttpError(500, "Failed to convert HTML to PDF")
    pdf_buffer.seek(0)

    # Extract the text from the generated PDF.
    reader = PdfReader(pdf_buffer)
    chunks = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            chunks.append(page_text)
    text = "\n".join(chunks).strip()

    # Return the extracted text as a plain value.
    return text
