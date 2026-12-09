
import streamlit as st

# page configuration
st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Main Heading
st.title("🤖 My AI Chatbot")
st.caption("Your personal AI assistant")

# Side bar
with st.sidebar:
    st.title("Settings")
    st.button("➕ New Chat")
    st.selectbox("Choose Model",
                ["Qwen 0.5B", "Other Models"])
    st.slider("Temperature", 0.0, 1.0, 0.7)


# Chat messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# Chat input
user_input = st.chat_input("Ask me anything ....")

if user_input:
    # Store user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.write(user_input)

    # Temporary response
    response = "Hello! your chatbot UI is working successfully"

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )

    with st.chat_message("assistant"):
        st.write(response)
