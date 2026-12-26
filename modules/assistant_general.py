"""Module 1 — Assistant IA général."""
import streamlit as st
from services.local_ai import generate
from services.database import new_conversation, save_message, list_conversations, get_messages
def render():
    st.title("Assistant IA général")
    if "chat_id" not in st.session_state:
        chats=list_conversations()
        st.session_state.chat_id=chats[0]["id"] if chats else new_conversation()
    left,right=st.columns([3,1])
    with right:
        if st.button("Nouvelle conversation"):
            st.session_state.chat_id=new_conversation()
            st.rerun()
        chats=list_conversations()
        if chats:
            labels={f'{c["title"]} · #{c["id"]}':c["id"] for c in chats}
            chosen=st.selectbox("Historique",list(labels))
            if st.button("Ouvrir cette conversation"):
                st.session_state.chat_id=labels[chosen]; st.rerun()
    for msg in get_messages(st.session_state.chat_id):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt=st.chat_input("Écrivez votre question…")
    if prompt:
        save_message(st.session_state.chat_id,"user",prompt)
        with st.chat_message("user"): st.markdown(prompt)
        try:
            answer=generate(prompt)
        except Exception as exc:
            answer=f"**Configuration nécessaire :** {exc}"
        save_message(st.session_state.chat_id,"assistant",answer)
        with st.chat_message("assistant"): st.markdown(answer)
