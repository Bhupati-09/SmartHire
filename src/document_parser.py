
from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader


SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}


def extract_text(filename: str, content: bytes) -> str:
    """
    Extract text from PDF, DOCX, or TXT resume/job-description files.
    """

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Please upload PDF, DOCX, or TXT."
        )

    if not content:
        raise ValueError("The uploaded file is empty.")

    if extension == ".txt":
        text = content.decode("utf-8-sig", errors="replace")

    elif extension == ".pdf":
        reader = PdfReader(BytesIO(content))

        if reader.is_encrypted:
            raise ValueError(
                "This PDF is password-protected. "
                "Please upload an unlocked PDF."
            )

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        text = "\n".join(pages)

    elif extension == ".docx":
        document = Document(BytesIO(content))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Also extract content from Word tables.
        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if cells:
                    paragraphs.append(" | ".join(cells))

        text = "\n".join(paragraphs)

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text was found. "
            "If this is a scanned PDF, OCR support is needed."
        )

    return text

