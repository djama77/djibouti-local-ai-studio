"""Export de rapports en TXT, DOCX et PDF."""
from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def export_report(title: str, body: str, fmt: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    safe = "".join(c for c in title if c.isalnum() or c in " -_").strip() or "rapport"
    target = output_dir / f"{safe}.{fmt}"
    if fmt == "txt":
        target.write_text(title + "\n\n" + body, encoding="utf-8")
    elif fmt == "docx":
        doc = Document()
        doc.add_heading(title, 0)
        for para in body.split("\n"):
            if para.strip(): doc.add_paragraph(para)
        doc.save(target)
    elif fmt == "pdf":
        styles = getSampleStyleSheet()
        story = [Paragraph(title.replace("&", "&amp;"), styles["Title"]), Spacer(1, 16)]
        for para in body.split("\n"):
            if para.strip():
                safe_para = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe_para, styles["BodyText"]))
                story.append(Spacer(1, 8))
        SimpleDocTemplate(str(target), pagesize=A4).build(story)
    else:
        raise ValueError("Format d'export inconnu.")
    return target
