"""Module 2 — Assistant documentaire."""
import streamlit as st
from config.settings import DOCUMENTS_DIR
from services.documents import extract_text
from services.local_ai import generate
from services.database import add_document
def render():
    st.title("Assistant documentaire")
    uploaded=st.file_uploader("Importer un document",type=["pdf","docx","txt"])
    if uploaded:
        path=DOCUMENTS_DIR/uploaded.name
        path.write_bytes(uploaded.getbuffer())
        st.success(f"Document enregistré localement : {path.name}")
        try:
            content,pages=extract_text(str(path))
            st.session_state.doc_text=content
            st.session_state.doc_name=uploaded.name
            add_document(uploaded.name,str(path),path.suffix.lower())
            st.caption(f"{len(content):,} caractères extraits · {len(pages)} unité(s) de lecture")
            with st.expander("Afficher le texte extrait"):
                st.text(content[:12000] or "Aucun texte détecté (PDF éventuellement scanné).")
        except Exception as exc: st.error(str(exc))
    content=st.session_state.get("doc_text","")
    if content:
        action=st.selectbox("Que souhaitez-vous faire ?",["Résumer le document","Extraire les idées principales","Poser une question sur le document"])
        question=st.text_area("Question ou consigne",placeholder="Ex. Quels sont les objectifs du programme ?")
        if st.button("Analyser le document",disabled=not content):
            task=question.strip() or action
            excerpt=content[:14000]
            prompt=f"Réponds uniquement à partir du document ci-dessous. Si l'information manque, dis-le. Cite les pages si elles sont fournies.\nTâche : {task}\nDOCUMENT :\n{excerpt}"
            try: st.markdown(generate(prompt,system="Tu es un assistant documentaire rigoureux. Ne complète pas les lacunes par des suppositions."))
            except Exception as exc: st.error(str(exc))
