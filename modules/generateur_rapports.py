"""Module 4 — Générateur de rapports."""

import streamlit as st


def render() -> None:
    st.title("Générateur de rapports")
    st.write("Préparez des rapports, comptes rendus, notes et courriers.")
    st.info(
        "Module en préparation : modèles de rédaction et export DOCX/PDF/TXT "
        "seront intégrés dans une prochaine étape."
    )
    report_type = st.selectbox(
        "Type de document",
        ["Rapport professionnel", "Rapport d'activité", "Compte rendu",
         "Note de synthèse", "Note administrative", "Courrier"],
    )
    st.text_area("Informations à intégrer", placeholder="Saisissez les faits et informations…")
    st.caption("Le générateur devra respecter les informations fournies sans inventer de faits.")
