"""Module 4 — Générateur de rapports."""
import streamlit as st
from config.settings import EXPORTS_DIR
from services.local_ai import generate
from services.reports import export_report
def render():
    st.title("Générateur de rapports")
    kind=st.selectbox("Type de document",["Rapport professionnel","Rapport d'activité","Compte rendu","Note de synthèse","Note administrative","Courrier"])
    title=st.text_input("Titre",value=kind)
    facts=st.text_area("Informations à intégrer",height=220,placeholder="Saisissez les faits, dates, chiffres et noms exacts…")
    if st.button("Rédiger le document",disabled=not facts.strip()):
        prompt=f"Rédige un {kind.lower()} intitulé « {title} » à partir des seuls éléments ci-dessous. N'invente aucun fait, chiffre, nom, date ni engagement. Marque [À COMPLÉTER] quand une information essentielle manque.\n\nÉLÉMENTS :\n{facts}"
        try: st.session_state.report_text=generate(prompt,system="Tu es un rédacteur administratif. Fidélité stricte aux informations fournies.")
        except Exception as exc: st.error(str(exc))
    result=st.text_area("Texte du document (modifiable)",value=st.session_state.get("report_text",""),height=300,key="report_edit")
    fmt=st.selectbox("Format d'export",["docx","pdf","txt"])
    if st.button("Exporter le document",disabled=not result.strip()):
        try:
            path=export_report(title,result,fmt,EXPORTS_DIR)
            st.success(f"Document créé : {path.name}")
            st.download_button("Télécharger le document",path.read_bytes(),file_name=path.name)
        except Exception as exc: st.error(str(exc))
