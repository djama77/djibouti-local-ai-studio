"""Module 2 — Assistant documentaire."""

import streamlit as st


def render() -> None:
    st.title("Assistant documentaire")
    st.write("Importer un PDF, un document Word ou un fichier texte pour l'étudier.")
    st.info(
        "Module en préparation : lecture PDF/DOCX/TXT, extraction du texte, "
        "résumés et questions-réponses seront ajoutés à l'étape documentaire."
    )
    st.file_uploader("Choisir un document", type=["pdf", "docx", "txt"])
