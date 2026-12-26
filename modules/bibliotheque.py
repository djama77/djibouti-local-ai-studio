"""Module 3 — Bibliothèque intelligente."""

import streamlit as st


def render() -> None:
    st.title("Bibliothèque intelligente")
    st.write("Conservez les références de vos documents et retrouvez-les facilement.")
    st.info(
        "Module en préparation : enregistrement des références, mots-clés, "
        "notes et recherche dans le catalogue local."
    )
    st.text_input("Rechercher dans la bibliothèque", placeholder="Titre ou mot-clé…")
