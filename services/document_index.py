"""Indexation documentaire locale et recherche par mots-clés.""" 
from services.database import add_document, save_document_chunks
from services.documents import extract_text


def index_file(path, category="Autres documents", keywords="", notes="", year="", source_org=""):
    """Extrait et indexe un fichier local sans déplacer l'original."""
    from pathlib import Path
    file_path = Path(path).expanduser()
    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")
    content, pages = extract_text(str(file_path))
    if not content.strip():
        raise ValueError("Aucun texte n'a été extrait. Le PDF est peut-être scanné ou vide.")
    document_id = add_document(
        file_path.name, str(file_path.resolve()), file_path.suffix.lower(),
        keywords, notes, category, year, source_org
    )
    save_document_chunks(document_id, pages)
    return document_id, len(content), len(pages)
