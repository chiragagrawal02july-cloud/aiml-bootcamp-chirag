
import streamlit as st
import ollama
import sqlite3

# Create Database
conn = sqlite3.connect("memory.db")
cursor = conn.cursor()

# Create memory table
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT, 
    information TEXT NOT NULL
)
""")

conn.commit()
conn.close()


# page configuration
st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

model = "qwen2.5:3b"

system_prompt = """
You are a helpful AI assistant.

- Answer clearly and accurately.
- Remember information the user has shared earlier in the conversation.
- Always consider the complete coversation history.
- Remember previous messages in the conversation.
- Never invent facts.
- Use simple and friendly language.
- If you don't know something, admit it.
- Keep answers concise unless more detail is requested.
"""

# Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

st.title("🤖 My AI Chatbot")
st.caption("Powered by Ollama + Qwen 2.5 (3B)")


# Welcome screen
if len(st.session_state.messages) == 1:

    st.markdown("### Welcome! 👋")

    st.write("How can I help you today?")

    st.markdown("""
    - 💡 Explain Machine Learning
    - 🐍 Help with Python programming
    - 🧠 Explain Deep Learning
    - 🤖 Answer AI-related questions
    """)


# Display conversation history
for message in st.session_state.messages:

    if message["role"] != "system":

        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# Sidebar
with st.sidebar:
    st.title("Settings")

    if st.button("➕ New Chat"):
        st.session_state.messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]
        st.rerun()

    st.markdown("----")
    st.write("Model:", model)

# chat input
user_input = st.chat_input("Ask me anything ...")

if user_input:

    # display user messages
    with st.chat_message("user"):
        st.markdown(user_input)

    # add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })


    # Generate AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking...."):

            response = ollama.chat(
                model=model, messages=st.session_state.messages,
                options={"temperature": 0.3,
                        "num_predict": 1024}
            )

            answer = response["message"]["content"]
            st.markdown(answer)

    # save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
