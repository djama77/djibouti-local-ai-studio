"""Paramètres centraux de Djibouti Local AI Studio."""

from pathlib import Path

APP_NAME = "Djibouti Local AI Studio"
APP_VERSION = "0.1.0"

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "app.db"
EXPORTS_DIR = BASE_DIR / "exports"
LOGS_DIR = BASE_DIR / "logs"

# Les modèles locaux seront configurés lors de la phase d'intégration GPT4All.
MODELS_DIR = BASE_DIR / "models"


def ensure_directories() -> None:
    """Crée les dossiers locaux nécessaires, sans toucher aux documents personnels."""
    for directory in (DATABASE_DIR, EXPORTS_DIR, LOGS_DIR, MODELS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
