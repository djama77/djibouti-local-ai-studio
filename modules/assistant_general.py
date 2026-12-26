"""Module 1 — Assistant IA général."""

import streamlit as st


def render() -> None:
    st.title("Assistant IA général")
    st.write("Posez une question, demandez une explication ou préparez un texte.")
    st.info(
        "Module en préparation : le moteur IA local GPT4All et le modèle GGUF "
        "seront raccordés après les tests de compatibilité sur le PC."
    )
    prompt = st.text_area("Votre message", placeholder="Écrivez votre question ici…")
    st.button("Envoyer", disabled=True, help="Disponible après l'intégration du modèle local.")
