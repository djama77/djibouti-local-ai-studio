"""Module 3 — Bibliothèque intelligente."""
import streamlit as st
from services.database import add_document, search_documents
from config.settings import DOCUMENTS_DIR
def render():
    st.title("Bibliothèque intelligente")
    st.write("Catalogue local des références ; les originaux ne sont ni déplacés ni supprimés.")
    with st.form("add_ref"):
        title=st.text_input("Titre du document")
        path=st.text_input("Chemin complet du fichier")
        keywords=st.text_input("Mots-clés")
        notes=st.text_area("Notes")
        submitted=st.form_submit_button("Enregistrer la référence")
    if submitted:
        if title.strip() and path.strip():
            try: add_document(title.strip(),path.strip(),__import__("pathlib").Path(path).suffix.lower(),keywords,notes); st.success("Référence enregistrée.")
            except Exception as exc: st.error(str(exc))
        else: st.warning("Le titre et le chemin sont nécessaires.")
    query=st.text_input("Rechercher par titre, mot-clé ou note")
    for row in search_documents(query):
        with st.container(border=True):
            st.markdown(f"**{row['title']}** · {row['file_type'] or 'type inconnu'}")
            st.caption(row["file_path"])
            if row["keywords"]: st.write("Mots-clés :",row["keywords"])
            if row["notes"]: st.write(row["notes"])
