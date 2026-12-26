"""Module 5 — Recherche intelligente dans le PC."""
import streamlit as st
from pathlib import Path
from services.file_search import search_files, SUPPORTED
def render():
    st.title("Recherche intelligente dans le PC")
    st.warning("La recherche est limitée au dossier que vous choisissez ci-dessous.")
    root=st.text_input("Chemin du dossier autorisé",placeholder=r"C:\Users\VotreNom\Documents")
    query=st.text_input("Nom de fichier contenant…")
    chosen=st.multiselect("Types de fichiers",sorted(SUPPORTED),default=[".pdf",".docx",".txt"])
    if st.button("Rechercher",disabled=not root.strip()):
        try: st.session_state.search_results=search_files(root,query,chosen)
        except Exception as exc: st.error(str(exc))
    results=st.session_state.get("search_results",[])
    st.caption(f"{len(results)} résultat(s) affiché(s), maximum 150.")
    for item in results:
        with st.container(border=True):
            st.markdown(f"**{item['name']}**")
            st.caption(f"{item['type']} · {item['modified']} · {item['size']:,} octets")
            st.code(item["path"])
            if st.button("Ouvrir",key="open_"+str(abs(hash(item["path"])))):
                import os
                try: os.startfile(item["path"])
                except Exception as exc: st.error(str(exc))
