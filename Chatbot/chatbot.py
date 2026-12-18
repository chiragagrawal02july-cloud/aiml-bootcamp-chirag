import sqlite3
import ollama
import streamlit as st

# Page configuration (must be the first Streamlit command)
st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide",
)

MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are a helpful AI assistant.

- Answer clearly and accurately.
- Remember information the user has shared earlier in the conversation.
- Always consider the complete conversation history.
- Never invent facts.
- Use simple and friendly language.
- If you don't know something, admit it.
- Keep answers concise unless more detail is requested.
""".strip()


@st.cache_resource(show_spinner=False)
def get_db():
    """Create and reuse a single SQLite connection across Streamlit reruns."""
    conn = sqlite3.connect("memory.db", check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            information TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def save_memory(info: str):
    """Save a user fact into SQLite memory."""
    conn = get_db()
    conn.execute("INSERT INTO user_memory (information) VALUES (?)", (info,))
    conn.commit()


def load_memories() -> list[str]:
    """Fetch all saved user facts from SQLite memory."""
    conn = get_db()
    rows = conn.execute("SELECT information FROM user_memory").fetchall()
    return [row[0] for row in rows]


def create_initial_messages() -> list[dict]:
    """Return a fresh conversation starting with the system prompt."""
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def build_messages_with_memory() -> list[dict]:
    """Attach saved database memories to the system prompt without mutating session state."""
    messages = list(st.session_state.messages)
    memories = load_memories()
    if memories:
        mem_text = "\n".join(f"- {mem}" for mem in memories)
        messages[0] = {
            "role": "system",
            "content": f"{SYSTEM_PROMPT}\n\nSaved user memories:\n{mem_text}",
        }
    return messages


def stream_reply(messages: list[dict]):
    """Stream response chunks from Ollama so tokens appear immediately."""
    stream = ollama.chat(
        model=MODEL,
        messages=messages,
        stream=True,
        options={"temperature": 0.2, "num_predict": 1024},
    )
    for chunk in stream:
        yield chunk["message"]["content"]


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = create_initial_messages()

st.title("🤖 My AI Chatbot")
st.caption("Powered by Ollama + Qwen 2.5 (3B)")

# Welcome screen
welcome_placeholder = st.empty()
if len(st.session_state.messages) == 1:
    with welcome_placeholder.container():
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
        st.session_state.messages = create_initial_messages()
        st.rerun()

    st.markdown("----")
    st.write("Model:", MODEL)

# Chat input
user_input = st.chat_input("Ask me anything ...")

if user_input:
    welcome_placeholder.empty()

    if user_input.lower().startswith("remember"):
        save_memory(user_input)

    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
    })

    messages_to_send = build_messages_with_memory()

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(stream_reply(messages_to_send))
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
            })
        except Exception as e:
            st.error(f"Could not get a response from Ollama ({MODEL}): {e}")
