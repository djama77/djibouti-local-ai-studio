"""Module 2 — Assistant documentaire connecté à la bibliothèque locale."""
import streamlit as st
from config.settings import DOCUMENTS_DIR
from services.document_index import index_file
from services.database import (
    search_documents, search_document_chunks, list_document_chunks,
)
from services.local_ai import generate

CATEGORIES = [
    "PND ADEEG", "SNDS", "RGPH-3", "EDAM5", "REGED",
    "Rapports INSTAD", "Ali-Sabieh", "Autres documents",
]


def render():
    st.title("Assistant documentaire")
    st.write("Interroge un document ou plusieurs sources de ta bibliothèque, sans envoyer les fichiers sur Internet.")
    with st.expander("Importer un nouveau document", expanded=not bool(st.session_state.get("doc_ready"))):
        uploaded = st.file_uploader("Choisir un PDF, DOCX ou TXT", type=["pdf", "docx", "txt"])
        category = st.selectbox("Classer dans", CATEGORIES, key="upload_category")
        keywords = st.text_input("Mots-clés du document", key="upload_keywords")
        if uploaded and st.button("Enregistrer et indexer le document"):
            try:
                DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
                import uuid
                safe_name = f"{uuid.uuid4().hex[:8]}_{uploaded.name}"
                target = DOCUMENTS_DIR / safe_name
                target.write_bytes(uploaded.getbuffer())
                doc_id, char_count, page_count = index_file(str(target), category, keywords)
                st.session_state["selected_doc_id"] = doc_id
                st.session_state["doc_ready"] = True
                st.success(f"Document indexé : {char_count:,} caractères · {page_count} page(s)/partie(s).")
            except Exception as exc:
                st.error(f"Importation impossible : {exc}")

    documents = search_documents()
    if not documents:
        st.info("La bibliothèque est vide. Importe un document ci-dessus ou ajoute-le depuis le module Bibliothèque.")
        return

    options = {f"{row['title']} — {row['category']}": row["id"] for row in documents}
    labels = ["Toute la bibliothèque"] + list(options.keys())
    default_label = next((label for label, doc_id in options.items()
                          if doc_id == st.session_state.get("selected_doc_id")), labels[0])
    selected = st.selectbox("Périmètre", labels, index=labels.index(default_label))
    selected_id = options.get(selected)
    category_filter = st.selectbox(
        "Limiter à une catégorie (facultatif)",
        ["Toutes les catégories"] + CATEGORIES,
    )
    task_type = st.selectbox(
        "Que souhaites-tu faire ?",
        ["Poser une question", "Résumer le document", "Extraire les idées principales",
         "Trouver des indicateurs", "Préparer une synthèse régionale"]
    )
    question = st.text_area(
        "Question ou consigne",
        placeholder="Ex. Quels indicateurs du PND permettent de suivre les résultats régionaux ?"
    )
    if st.button("Rechercher et interroger le modèle local"):
        try:
            if selected_id and task_type != "Poser une question":
                hits = list_document_chunks(selected_id, limit=12)
            else:
                search_text = question.strip()
                if not search_text and task_type == "Trouver des indicateurs":
                    search_text = "indicateurs objectifs résultats cibles"
                elif not search_text and task_type == "Préparer une synthèse régionale":
                    search_text = "région population services résultats"
                elif not search_text and task_type == "Extraire les idées principales":
                    search_text = "objectif résultats recommandations"
                elif not search_text and task_type == "Résumer le document":
                    st.warning("Sélectionne un document précis pour le résumer, ou saisis une question pour rechercher dans plusieurs documents.")
                    return
                hits = search_document_chunks(
                    search_text, category=category_filter, limit=12,
                    document_id=selected_id,
                )
            if not hits:
                st.warning("Aucun passage correspondant. Vérifie que le document est indexé et contient du texte, puis essaie d'autres mots-clés.")
                return

            context_parts = []
            for hit in hits:
                context_parts.append(
                    f"[Source : {hit['title']} | Catégorie : {hit['category']} | Page : {hit['page_number']} ]\n{hit['chunk_text']}"
                )
            context = "\n\n".join(context_parts)[:10500]
            task = question.strip() or task_type
            prompt = (
                "Réponds en français en t'appuyant exclusivement sur les extraits ci-dessous. "
                "N'invente aucun chiffre, indicateur, date ou référence. Si les extraits ne suffisent pas, "
                "indique précisément ce qui manque. Cite le titre et la page de chaque information importante. "
                "Si plusieurs documents sont mobilisés, distingue clairement leurs apports.\n\n"
                f"DEMANDE : {task}\n\nEXTRAITS DOCUMENTAIRES :\n{context}"
            )
            st.markdown(generate(
                prompt,
                system="Tu es un assistant documentaire rigoureux spécialisé dans les documents institutionnels et statistiques. Distingue les faits documentés des propositions et signale les informations manquantes."
            ))
            with st.expander("Voir les passages utilisés"):
                for hit in hits:
                    st.caption(
                        f"{hit['title']} · {hit['category']} · page {hit['page_number']} "
                        f"· pertinence {hit.get('score', 'document sélectionné')}"
                    )
                    st.write(hit["chunk_text"][:1200])
        except Exception as exc:
            st.error(f"Analyse impossible : {exc}")
