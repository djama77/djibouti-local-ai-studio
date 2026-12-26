"""Module 5 — Recherche intelligente dans le PC."""

import streamlit as st


def render() -> None:
    st.title("Recherche intelligente dans le PC")
    st.write("Recherchez des fichiers dans les dossiers que vous aurez autorisés.")
    st.warning(
        "La recherche locale n'est pas encore activée. Aucun dossier de votre "
        "ordinateur n'est parcouru à ce stade."
    )
    st.text_input("Nom, extension ou mots à rechercher")
    st.caption("La sélection explicite des dossiers sera nécessaire avant toute indexation.")
