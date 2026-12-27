"""Module 3 — Bibliothèque intelligente et classement documentaire."""
from pathlib import Path
import streamlit as st
from services.database import search_documents, count_indexed_documents
from services.document_index import index_file

CATEGORIES = [
    "PND ADEEG", "SNDS", "RGPH-3", "EDAM5", "REGED",
    "Rapports INSTAD", "Ali-Sabieh", "Autres documents",
]


def render():
    st.title("Bibliothèque documentaire intelligente")
    st.write("Classe tes documents de référence et retrouve leur contenu. Les fichiers originaux restent à leur emplacement.")
    st.metric("Documents indexés", count_indexed_documents())

    with st.expander("Ajouter un document à la bibliothèque", expanded=True):
        with st.form("index_document_form"):
            path = st.text_input("Chemin complet du fichier sur ton ordinateur",
                                 placeholder=r"C:\Documents\PND_ADEEG.pdf")
            category = st.selectbox("Catégorie", CATEGORIES)
            year = st.text_input("Année ou période (facultatif)", placeholder="2025-2030")
            source_org = st.text_input("Institution / source", placeholder="INSTAD, Ministère, ...")
            keywords = st.text_input("Mots-clés", placeholder="indicateurs, population, développement...")
            notes = st.text_area("Description ou notes (facultatif)")
            submitted = st.form_submit_button("Indexer le document")
        if submitted:
            if not path.strip():
                st.warning("Indique le chemin du fichier.")
            else:
                try:
                    doc_id, char_count, page_count = index_file(
                        path.strip(), category, keywords, notes, year, source_org
                    )
                    st.success(f"Document indexé : {char_count:,} caractères · {page_count} page(s)/partie(s).")
                except Exception as exc:
                    st.error(f"Indexation impossible : {exc}")

    st.divider()
    st.subheader("Mes documents")
    col1, col2 = st.columns([2, 1])
    with col1:
        query = st.text_input("Rechercher un titre, mot-clé, institution ou note")
    with col2:
        category_filter = st.selectbox("Catégorie", ["Toutes les catégories"] + CATEGORIES)
    rows = search_documents(query, category_filter)
    st.caption(f"{len(rows)} document(s) correspondant(s)")
    for row in rows:
        with st.container(border=True):
            st.markdown(f"**{row['title']}**")
            st.caption(f"{row['category']} · {row['file_type'] or 'type inconnu'} · {row['year'] or 'année non précisée'}")
            st.write(row["file_path"])
            if row["source_org"]:
                st.write("Source :", row["source_org"])
            if row["keywords"]:
                st.write("Mots-clés :", row["keywords"])
            if row["notes"]:
                st.write(row["notes"])
            if row["indexed_at"]:
                st.caption("Contenu indexé localement")
            else:
                st.caption("Référence enregistrée, mais contenu non indexé")
            if Path(row["file_path"]).is_file():
                if st.button("Ouvrir le fichier", key=f"open_{row['id']}"):
                    try:
                        import os
                        os.startfile(row["file_path"])
                    except Exception as exc:
                        st.error(f"Ouverture impossible : {exc}")
