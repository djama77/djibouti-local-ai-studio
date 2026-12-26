"""Point d'entrée de Djibouti Local AI Studio."""
import streamlit as st
from config.settings import APP_NAME, APP_VERSION, MODELS_DIR
from services.database import initialize_database
from modules import assistant_general, assistant_documentaire, bibliotheque, generateur_rapports, recherche_pc, dictee_transcription
st.set_page_config(page_title=APP_NAME,page_icon="🤖",layout="wide",initial_sidebar_state="expanded")
initialize_database()
PAGES={
 "Assistant IA général":assistant_general.render,
 "Assistant documentaire":assistant_documentaire.render,
 "Bibliothèque intelligente":bibliotheque.render,
 "Générateur de rapports":generateur_rapports.render,
 "Recherche dans le PC":recherche_pc.render,
 "Dictée vocale et transcription":dictee_transcription.render,
}
st.sidebar.title("Djibouti Local AI Studio")
st.sidebar.caption(f"Version {APP_VERSION} · Traitement local")
st.sidebar.subheader("Configuration du modèle IA")
st.sidebar.caption("Placez un modèle GGUF compatible dans le dossier models/. Saisissez son nom exact ci-dessous.")
st.sidebar.text_input("Fichier du modèle GGUF",key="local_model_name",placeholder="exemple.gguf")
st.sidebar.caption(f"Dossier des modèles : {MODELS_DIR}")
st.sidebar.divider()
selected=st.sidebar.radio("Modules",list(PAGES))
st.sidebar.divider()
st.sidebar.caption("Les fichiers personnels restent sur cet ordinateur. Aucun dossier n'est parcouru sans sélection.")
PAGES[selected]()
