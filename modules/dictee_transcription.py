"""Module 6 — Dictée vocale et transcription."""

import streamlit as st


def render() -> None:
    st.title("Dictée vocale et transcription")
    st.write("Préparez des notes et des textes à partir de votre voix.")
    st.info(
        "Module en préparation : le microphone et un moteur de transcription "
        "local seront testés séparément. Le français est prioritaire."
    )
    st.caption("Aucun enregistrement n'est effectué par cette version de démarrage.")
