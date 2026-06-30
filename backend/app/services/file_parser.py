"""Extracts plain text from uploaded resume files (PDF, DOCX) or plain text."""

import io

from fastapi import UploadFile, HTTPException
import pypdf
import docx


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    text_parts = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        text_parts.append(extracted)
    text = "\n".join(text_parts).strip()
    if not text:
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from PDF (it may be a scanned image).",
        )
    return text


def extract_text_from_docx(file_bytes: bytes) -> str:
    document = docx.Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    text = "\n".join(paragraphs).strip()
    if not text:
        raise HTTPException(status_code=422, detail="DOCX file appears to be empty.")
    return text


async def extract_resume_text(file: UploadFile) -> str:
    """Dispatches to the right parser based on file extension/content-type."""
    filename = (file.filename or "").lower()
    file_bytes = await file.read()

    if filename.endswith(".pdf") or file.content_type == "application/pdf":
        return extract_text_from_pdf(file_bytes)

    if filename.endswith(".docx") or "wordprocessingml" in (file.content_type or ""):
        return extract_text_from_docx(file_bytes)

    if filename.endswith(".txt") or (file.content_type or "").startswith("text/"):
        return file_bytes.decode("utf-8", errors="ignore").strip()

    raise HTTPException(
        status_code=400,
        detail="Unsupported file type. Please upload a .pdf, .docx, or .txt file.",
    )
