"""Extraction de texte depuis PDF, DOCX et TXT avec repères de page."""
from pathlib import Path


def extract_text(path: str) -> tuple[str, list[tuple[int, str]]]:
    file_path = Path(path)
    ext = file_path.suffix.lower()
    if ext == ".txt":
        text = file_path.read_text(encoding="utf-8", errors="replace")
        return text, [(1, text)]
    if ext == ".docx":
        from docx import Document
        document = Document(str(file_path))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        text = "\n".join(paragraphs)
        return text, [(1, text)]
    if ext == ".pdf":
        try:
            import fitz
            with fitz.open(str(file_path)) as pdf:
                pages = [(index + 1, page.get_text("text")) for index, page in enumerate(pdf)]
        except ImportError:
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            pages = [(index + 1, page.extract_text() or "") for index, page in enumerate(reader.pages)]
        return "\n".join(page_text for _, page_text in pages), pages
    raise ValueError("Format non pris en charge. Utilisez PDF, DOCX ou TXT.")
