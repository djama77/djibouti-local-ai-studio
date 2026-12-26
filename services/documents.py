"""Extraction de texte depuis PDF, DOCX et TXT."""
from pathlib import Path

def extract_text(path: str) -> tuple[str, list[tuple[int, str]]]:
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".txt":
        text = p.read_text(encoding="utf-8", errors="replace")
        return text, [(1, text)]
    if ext == ".docx":
        from docx import Document
        doc = Document(str(p))
        text = "\n".join(x.text for x in doc.paragraphs if x.text.strip())
        return text, [(1, text)]
    if ext == ".pdf":
        try:
            import fitz
            pdf = fitz.open(str(p))
            pages = [(i + 1, page.get_text("text")) for i, page in enumerate(pdf)]
        except ImportError:
            from pypdf import PdfReader
            reader = PdfReader(str(p))
            pages = [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
        return "\n".join(t for _, t in pages), pages
    raise ValueError("Format non pris en charge. Utilisez PDF, DOCX ou TXT.")
