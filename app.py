import streamlit as st
import requests
import base64
from audio_recorder_streamlit import audio_recorder

#PAGE CONFIG
st.set_page_config(page_title=" AIT RAG Chatbot", layout="wide")

#SESSION INIT
if "chats" not in st.session_state:
    st.session_state.chats = {"Chat 1": []}
    st.session_state.current_chat = "Chat 1"

# SIDEBAR
st.sidebar.title("💬 Chat History")

# New Chat
if st.sidebar.button("➕ New Chat"):
    chat_name = f"Chat {len(st.session_state.chats) + 1}"
    st.session_state.chats[chat_name] = []
    st.session_state.current_chat = chat_name

# Switch Chats
for chat in st.session_state.chats:
    if st.sidebar.button(chat):
        st.session_state.current_chat = chat

# Clear Chat
if st.sidebar.button("🗑️ Clear Current Chat"):
    st.session_state.chats[st.session_state.current_chat] = []

st.sidebar.markdown("---")
st.sidebar.success("Backend Connected successfully")

#MAIN UI
st.title("🤖 AIT RAG Chatbot")
st.caption("Made by Premkumar")

chat_history = st.session_state.chats[st.session_state.current_chat]

#CHAT DISPLAY
for role, text, audio in chat_history:
    if role == "user":
        with st.chat_message("user"):
            st.write(text)
    else:
        with st.chat_message("assistant"):
            st.write(text)

            #decode base64 audio
            if audio:
                try:
                    audio_bytes = base64.b64decode(audio)
                    st.audio(audio_bytes, format="audio/mp3")
                except Exception as e:
                    st.warning("Audio playback failed")

#INPUT SECTION
st.markdown("---")

col1, col2 = st.columns([1, 4])

#MIC INPUT
with col1:
    st.markdown("🎤 Speak")
    audio_bytes = audio_recorder()

# ⌨️TEXT INPUT
with col2:
    user_text = st.chat_input("Type your message...")

#SEND REQUEST
if user_text or audio_bytes:
    try:
        #Decide input type
        if audio_bytes is not None:
            files = {"file": ("audio.wav", audio_bytes, "audio/wav")}
            response = requests.post(
                "http://127.0.0.1:8000/voice-chat",
                files=files
            )
        else:
            response = requests.post(
                "http://127.0.0.1:8000/chat",
                json={"question": user_text}
            )

        data = response.json()

        #Extract response
        user_msg = data.get("question", user_text)
        bot_msg = data.get("answer", "No response from backend")
        audio_data = data.get("audio", None)

        #Store chat
        st.session_state.chats[st.session_state.current_chat].append(
            ("user", user_msg, None)
        )
        st.session_state.chats[st.session_state.current_chat].append(
            ("bot", bot_msg, audio_data)
        )

        #Refresh UI
        st.rerun()

    except Exception as e:
        st.error(f" Backend error: {e}")
