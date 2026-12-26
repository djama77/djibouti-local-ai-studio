"""Module 6 — Dictée vocale et transcription locale."""
import streamlit as st
import tempfile
from pathlib import Path
from services.transcription import transcribe
from config.settings import EXPORTS_DIR
def render():
    st.title("Dictée vocale et transcription")
    st.info("Sur un PC de 8 Go de RAM, le modèle Whisper base en CPU/int8 est facultatif et peut être lent. La première installation du modèle nécessite Internet.")
    language=st.selectbox("Langue",["fr","en","so","ar"],format_func=lambda x:{"fr":"Français","en":"Anglais","so":"Somali (à tester)","ar":"Arabe"}[x])
    audio=st.audio_input("Enregistrer une dictée avec le microphone")
    uploaded=st.file_uploader("Ou importer un audio",type=["wav","mp3","m4a","ogg","webm"])
    source=audio or uploaded
    if source and st.button("Transcrire localement"):
        suffix=Path(getattr(source,"name","recording.wav")).suffix or ".wav"
        tmp=None
        try:
            with tempfile.NamedTemporaryFile(delete=False,suffix=suffix) as f:
                f.write(source.getvalue()); tmp=f.name
            st.session_state.transcript=transcribe(tmp,language)
        except Exception as exc: st.error(str(exc))
        finally:
            if tmp and Path(tmp).exists(): Path(tmp).unlink()
    text=st.text_area("Texte transcrit et modifiable",value=st.session_state.get("transcript",""),height=220,key="transcript_edit")
    if st.button("Enregistrer en TXT",disabled=not text.strip()):
        EXPORTS_DIR.mkdir(parents=True,exist_ok=True)
        path=EXPORTS_DIR/"transcription.txt"; path.write_text(text,encoding="utf-8")
        st.download_button("Télécharger le texte",path.read_bytes(),file_name=path.name)
