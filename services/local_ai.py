"""Connexion facultative au moteur GPT4All local."""
from pathlib import Path
import streamlit as st
from config.settings import MODELS_DIR

def generate(prompt: str, system: str = "Tu es un assistant utile. Réponds en français et n'invente pas les faits.") -> str:
    model_name = st.session_state.get("local_model_name", "").strip()
    if not model_name:
        raise RuntimeError("Choisissez d'abord le nom du modèle GGUF dans la barre latérale.")
    model_path = MODELS_DIR / model_name
    if not model_path.is_file():
        raise FileNotFoundError(f"Modèle introuvable : {model_path}. Placez le fichier GGUF dans le dossier models.")
    try:
        from gpt4all import GPT4All
    except ImportError as exc:
        raise RuntimeError("Le paquet GPT4All n'est pas installé. Exécutez : pip install gpt4all") from exc
    with st.spinner("Le modèle local prépare la réponse…"):
        model = GPT4All(model_name=model_name, model_path=str(MODELS_DIR), allow_download=False)
        try:
            with model.chat_session(system):
                answer = model.generate(prompt, max_tokens=700, temp=0.3)
        finally:
            del model
    return answer.strip()
