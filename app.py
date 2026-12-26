"""Point d'entrée de Djibouti Local AI Studio."""

import streamlit as st

from config.settings import APP_NAME, APP_VERSION
from services.database import initialize_database
from modules import (
    assistant_general,
    assistant_documentaire,
    bibliotheque,
    generateur_rapports,
    recherche_pc,
    dictee_transcription,
)

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()

PAGES = {
    "Assistant IA général": assistant_general.render,
    "Assistant documentaire": assistant_documentaire.render,
    "Bibliothèque intelligente": bibliotheque.render,
    "Générateur de rapports": generateur_rapports.render,
    "Recherche dans le PC": recherche_pc.render,
    "Dictée vocale et transcription": dictee_transcription.render,
}

st.sidebar.title("Djibouti Local AI Studio")
st.sidebar.caption(f"Version {APP_VERSION} · Application locale")
selected_page = st.sidebar.radio("Navigation", list(PAGES.keys()))

st.sidebar.divider()
st.sidebar.caption("Objectif : traitement local, sans API cloud payante obligatoire.")
st.sidebar.caption("Les fonctions en cours de développement seront clairement signalées.")

PAGES[selected_page]()
