

import streamlit as st
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Qwen AI Assistant",
    page_icon="🤖",
    layout="wide"
)

MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"

# --------------------------------
# 2. LOAD QWEN MODEL
# --------------------------------

@st.cache_resource(show_spinner=False)
def load_model():

    device = "cuda" if torch.cuda.is_available() else "cpu"

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME
    )

    model.to(device)
    model.eval()

    return tokenizer, model, device


# --------------------------------
# 3. GENERATE AI RESPONSE
# --------------------------------

def generate_response(messages, temperature):

    tokenizer, model, device = load_model()

    # Convert conversation into Qwen chat format
    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True
    ).to(device)

    # Generation settings
    generation_args = {
        "max_new_tokens": 256,
        "pad_token_id": tokenizer.eos_token_id,
        "repetition_penalty": 1.1
    }

    if temperature > 0:

        generation_args["do_sample"] = True
        generation_args["temperature"] = temperature
        generation_args["top_p"] = 0.9

    else:

        generation_args["do_sample"] = False

    # Generate response
    with torch.inference_mode():

        outputs = model.generate(
            **inputs,
            **generation_args
        )

    # Extract only newly generated tokens
    input_length = inputs["input_ids"].shape[-1]

    generated_tokens = outputs[0][input_length:]

    response = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    )

    return response.strip()


# --------------------------------
# 4. CUSTOM CSS
# --------------------------------

st.markdown("""
<style>

/* Main background - WHITE */
.stApp {
    background-color: #ffffff !important;
    color: #1e293b;
}

[data-testid="stMain"] {
    background-color: #ffffff !important;
}

/* Main content */
.block-container {
    background-color: #ffffff;
    max-width: 1100px;
    padding-top: 2rem;
}

/* Sidebar - DARK */
[data-testid="stSidebar"] {
    background-color: #ffffff !important;
}

}

/* Sidebar text colour */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label {
    color: #1e293b !important;
}


/* Main headings - DARK TEXT */
h1, h2, h3 {
    color: #111827 !important;
}

/* Normal text */
.stApp p {
    color: #334155;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #f1f5f9 !important;
    color: #1e293b !important;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    padding: 15px;
}

/* Bottom chat area - WHITE */
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background-color: #ffffff !important;
}

/* Chat input */
[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 14px !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #ffffff !important;
    color: #1e293b !important;
}

/* Buttons */
.stButton > button {
    background-color: white;
    color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# 5. SESSION STATE
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------
# 6. SIDEBAR
# --------------------------------

with st.sidebar:

    st.title("🤖 Qwen AI")

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("Settings")

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1
    )

    st.divider()

    st.caption("Model: Qwen 2.5 0.5B")
    st.caption("Powered by Hugging Face")


# --------------------------------
# 7. MAIN CHAT INTERFACE
# --------------------------------

st.title("🤖 Qwen AI Assistant")

st.caption("Your personal AI assistant powered by Qwen")


# Welcome screen
if len(st.session_state.messages) == 0:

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

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# --------------------------------
# 8. USER INPUT
# --------------------------------

user_input = st.chat_input("Message Qwen AI...")


if user_input:

    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # System instruction + conversation history
    conversation = [
    {
        "role": "system",
        "content": """
        You are a helpful and intelligent AI assistant.

        Follow these rules:
        1. Always consider the complete conversation history.
        2. Remember information the user has shared earlier in the conversation.
        3. If the user asks about something they mentioned earlier, use that information.
        4. Never invent personal information or facts.
        5. If you don't know something, honestly say you don't know.
        6. Give clear, relevant and simple answers.
        7. Do not make up movie characters, names or stories.
        """
        }
    ] + st.session_state.messages
    st.write("DEBUG - Conversation History:")
    st.json(conversation)

    # Generate actual Qwen response
    with st.chat_message("assistant"):

        with st.spinner("Qwen is thinking... 🤔"):

            try:

                response = generate_response(
                    conversation,
                    temperature
                )

                st.markdown(response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

            except Exception as e:

                st.error(f"Something went wrong: {e}")
