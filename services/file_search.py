"""Recherche limitée aux dossiers explicitement choisis."""
from pathlib import Path
from datetime import datetime
import os

SUPPORTED = {".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".png", ".jpg", ".jpeg", ".webp"}
def search_files(root: str, query: str, extensions: list[str], limit: int = 150):
    base = Path(root).expanduser()
    if not base.is_dir():
        raise ValueError("Le dossier sélectionné n'existe pas.")
    q = query.casefold().strip()
    found = []
    for current, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in names:
            p = Path(current) / name
            if p.suffix.lower() not in extensions:
                continue
            if q and q not in name.casefold():
                continue
            try:
                stat = p.stat()
                found.append({"name": name, "path": str(p), "type": p.suffix.lower(),
                              "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                              "size": stat.st_size})
            except OSError:
                continue
            if len(found) >= limit:
                return found
    return found
