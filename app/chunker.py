import fitz  # PyMuPDF
import docx2txt
from io import BytesIO


def extract_pdf_text(file_bytes):
    pages = []
    pdf = fitz.open(stream=file_bytes.read(), filetype="pdf")

    for i, page in enumerate(pdf):
        text = page.get_text()
        pages.append({
            "page": i + 1,
            "text": text
        })

    return pages


def extract_docx_text(file_bytes):
    text = docx2txt.process(file_bytes)
    return [{"page": 1, "text": text}]


def recursive_chunk(paragraphs, chunk_size=500, overlap=100):
    chunks = []
    current = []
    current_length = 0

    for para in paragraphs:
        words = para.split()
        for word in words:
            current.append(word)
            current_length += 1

            if current_length >= chunk_size:
                chunks.append(" ".join(current))
                current = current[-overlap:]  # keep overlap
                current_length = len(current)

    if current:
        chunks.append(" ".join(current))

    return chunks


def chunk_text(text):
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    return recursive_chunk(paragraphs)
