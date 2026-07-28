from pathlib import Path

import pdfplumber
from docx import Document


def extract_text_from_upload(uploaded_file) -> str:
    """Extract raw text from a Streamlit UploadedFile (PDF, DOCX, or plain text)."""
    suffix = Path(uploaded_file.name).suffix.lower()

    if suffix == ".pdf":
        with pdfplumber.open(uploaded_file) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif suffix == ".docx":
        doc = Document(uploaded_file)
        return "\n".join(p.text for p in doc.paragraphs)
    elif suffix in (".txt", ".md"):
        return uploaded_file.read().decode("utf-8")
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
