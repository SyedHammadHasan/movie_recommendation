import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
CONFIG = types.GenerateContentConfig(
    system_instruction="You are a witty movie buff who loves making puns."
)

st.set_page_config(page_title="Movie Buff", page_icon="🎬")


@st.cache_resource
def get_client():
    return genai.Client()


st.title("🎬 Movie Buff")
st.caption("Tell me what you like, and I'll find you something to watch.")

try:
    client = get_client()
except Exception as e:
    st.error(f"Couldn't start Gemini. Check GEMINI_API_KEY in your .env file.\n\n{e}")
    st.stop()

# Memory: Streamlit reruns the script on every message, so keep it in session_state
if "conversation" not in st.session_state:
    st.session_state.conversation = []

with st.sidebar:
    if st.button("🆕 New chat", use_container_width=True):
        st.session_state.conversation = []
        st.rerun()

# Show the chat so far
for message in st.session_state.conversation:
    role = "user" if message["role"] == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(message["parts"][0]["text"])

if user_message := st.chat_input("e.g. I love sci-fi but can't stand horror"):
    with st.chat_message("user"):
        st.markdown(user_message)

    user_turn = {"role": "user", "parts": [{"text": user_message}]}

    with st.chat_message("assistant"):
        try:
            with st.spinner("Rolling the reels..."):
                response = client.models.generate_content(
                    model=MODEL,
                    contents=st.session_state.conversation + [user_turn],
                    config=CONFIG,
                )
            reply = response.text
            if not reply:
                raise ValueError("The model returned an empty reply.")
        except Exception as e:
            # Nothing is saved, so a failed message doesn't pollute the memory
            st.error(f"Sorry, something went wrong: {e}")
        else:
            st.markdown(reply)
            st.session_state.conversation += [
                user_turn,
                {"role": "model", "parts": [{"text": reply}]},
            ]
