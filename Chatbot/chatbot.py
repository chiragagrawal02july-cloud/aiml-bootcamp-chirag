import sqlite3
import ollama
import streamlit as st
import shutil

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
- If the user writes in Hinglish(Hindi in Roman script), understand their
meaning carefully and reply in clear, simple English unless they ask for Hinglish; 
never mix random words or other scripts.
- If you don't know something, admit it.
- Keep answers concise unless more detail is requested.
""".strip()


@st.cache_resource(show_spinner=False)
def get_db():
    """Create and reuse a single SQLite connection across Streamlit reruns."""
    conn = sqlite3.connect("memory.db", check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            information TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL
            )
    """)
    conn.commit()
    return conn


def backup_database():
    shutil.copy2("memory.db", "memory_backup.db")

def migrate_chat_messages():
    conn = get_db()

    # Check whether migration has already happened
    foreign_keys = conn.execute(
        "PRAGMA foreign_key_list(chat_messages)"
    ).fetchall()

    if foreign_keys:
        return False

    try:
        # Check for messages without a valid parent chat
        orphan_count = conn.execute("""
            SELECT COUNT(*)
            FROM chat_messages AS m
            LEFT JOIN chats AS c ON m.chat_id = c.id
            WHERE c.id IS NULL
        """).fetchone()[0]

        if orphan_count:
            raise ValueError(
                f"Found {orphan_count} messages without a valid chat."
            )

        # Disable foreign key checks before starting transaction
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.execute("BEGIN IMMEDIATE")

        # Step 1: Rename old table
        conn.execute("""
            ALTER TABLE chat_messages
            RENAME TO chat_messages_old
        """)

        # Step 2: Create new table with Foreign Key
        conn.execute("""
            CREATE TABLE chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                FOREIGN KEY (chat_id)
                REFERENCES chats(id)
                ON DELETE CASCADE
            )
        """)

        # Step 3: Copy existing messages
        conn.execute("""
            INSERT INTO chat_messages (id, chat_id, role, content)
            SELECT id, chat_id, role, content
            FROM chat_messages_old
        """)

        # Step 4: Delete old table
        conn.execute("DROP TABLE chat_messages_old")

        # Save changes
        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.execute("PRAGMA foreign_keys = ON")

def verify_foreign_key():
    conn = get_db()

    status = conn.execute("PRAGMA foreign_keys").fetchone()[0]

    foreign_keys = conn.execute(
        "PRAGMA foreign_key_list(chat_messages)"
    ).fetchall()

    errors = conn.execute("PRAGMA foreign_key_check").fetchall()

    return status, foreign_keys, errors

def test_cascade_delete():
    conn = get_db()

    try:
        # Create savepoint
        conn.execute("SAVEPOINT cascade_test")

        # Create temporary chat
        cur = conn.execute(
            "INSERT INTO chats (title) VALUES (?)",
            ("Cascade Test Chat",)
        )

        test_chat_id = cur.lastrowid

        # Insert temporary message
        conn.execute(
            """
            INSERT INTO chat_messages
            (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (test_chat_id, "user", "This is a test message")
        )

        # Count before deletion
        before = conn.execute(
            "SELECT COUNT(*) FROM chat_messages WHERE chat_id = ?",
            (test_chat_id,)
        ).fetchone()[0]

        # Delete temporary chat
        conn.execute(
            "DELETE FROM chats WHERE id = ?",
            (test_chat_id,)
        )

        # Count after deletion
        after = conn.execute(
            "SELECT COUNT(*) FROM chat_messages WHERE chat_id = ?",
            (test_chat_id,)
        ).fetchone()[0]

        return before, after

    finally:
        # Undo temporary test data
        conn.rollback()
    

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

def delete_chat(chat_id: int):
    conn = get_db()
    conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
    conn.commit()

def rename_chat(chat_id: int, new_title: str):
    conn = get_db()
    conn.execute("UPDATE chats SET title = ? WHERE id = ?",
    (new_title, chat_id))
    conn.commit()

def create_chat(first_message:str) -> int:
    """Create a new chat session in SQLite and return its ID."""
    conn = get_db()
    clean_title = " ".join(first_message.split())
    title = clean_title[:37] + "..." if len(clean_title) > 40 else clean_title
    cur = conn.execute("INSERT INTO chats (title) VALUES (?)", (title,))
    conn.commit()
    return cur.lastrowid

def save_chat_message(chat_id: int, role: str, content: str):
    """Save a single user or assistant message for a chat."""
    conn = get_db()
    conn.execute("""INSERT INTO chat_messages (chat_id, role, content) VALUES
    (?, ?, ?)""", (chat_id, role, content))
    conn.commit()
      
def load_chats() -> list[tuple[int, str]]:
    """Return all saved chats (newest first)."""
    conn = get_db()
    return conn.execute("SELECT id, title FROM chats ORDER BY id DESC").fetchall()

def load_chat_messages(chat_id:int) -> list[dict]:
    """Load all messages for a selected chat ID."""
    conn = get_db()
    rows = conn.execute("""SELECT role, content FROM chat_messages WHERE
    chat_id = ? ORDER BY id ASC""", (chat_id,)).fetchall()
    return create_initial_messages() + [
        {"role": role, "content": content} for role, content in rows
    ]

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

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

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
    if message["role"] == "system":
        continue

    if message["role"] == "user":
        with st.chat_message("user"):
            st.markdown(
                f"""
                <div style="
                    background-color: #DCF8C6;
                    padding: 12px 16px;
                    border-radius: 18px 18px 4px
                """
            )

# Sidebar
with st.sidebar:
    st.title("Settings")
    if st.button("Create Database Backup!", use_container_width=True):
        backup_database()
        st.success("Backup created successfully!")

    if st.button("Migrate Database", use_container_width=True):
        try:
            migrated = migrate_chat_messages()

            if migrated:
                st.success("Database migration successful!")
            else:
                st.info("Migration already completed!")

        except Exception as e:
            st.error(f"Migration failed: {e}")

    if st.button("Verify Foreign Key"):
        status, foreign_keys, errors = verify_foreign_key()
        
        if status == 1 and foreign_keys and not errors:
            st.success("Foreign Key is working correctly!")
            st.write("Foreign Key enabled:", status)
            st.write("Relationship:", foreign_keys)
            st.write("Database errors:", errors)
        else:
            st.error("Foreign Key verification failed!")
            st.write("Status:", status)
            st.write("Relationship:", foreign_keys)
            st.write("Errors:", errors)

    if st.button("Test CASCADE Delete"):
        before, after = test_cascade_delete()
        st.write("Message before deletion:", before)
        st.write("Message after deletion:", after)

        if before == 1 and after == 0:
            st.success("ON DELETE CASCADE is working correctly!")
        else:
            st.error("CASCADE test failed!")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.current_chat_id = None


    st.markdown("----")
    st.subheader("Chat History")

    for chat_id, title in load_chats():

        col1, col2 = st.columns([0.85, 0.15])

        # Chat name
        with col1:
            if st.button(
                title,
                key=f"open_{chat_id}",
                use_container_width=True
            ):
                st.session_state.current_chat_id = chat_id
                st.session_state.messages = load_chat_messages(chat_id)
                st.rerun()

        # Three dots menu
        with col2:
            with st.popover("⋮"):

                # Rename
                new_title = st.text_input(
                    "Chat title",
                    value=title,
                    key=f"rename_input_{chat_id}"
                )

                if st.button("Rename", key=f"rename_{chat_id}"):
                    if new_title.strip():
                        rename_chat(chat_id, new_title.strip())
                        st.rerun()
                    else:
                        st.warning("Title cannot be empty!")

                # Delete
                if st.button("🗑️ Delete", key=f"delete_{chat_id}"):
                    delete_chat(chat_id)

                    if st.session_state.current_chat_id == chat_id:
                        st.session_state.current_chat_id = None
                        st.session_state.messages = create_initial_messages()

                    st.rerun()
    st.write("Model:", MODEL)

# Chat input
user_input = st.chat_input("Ask me anything ...")

if user_input:
    welcome_placeholder.empty()

    if user_input.lower().startswith("remember"):
        save_memory(user_input)

    if st.session_state.current_chat_id is None:
        st.session_state.current_chat_id = create_chat(user_input)

    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
    })

    save_chat_message(st.session_state.current_chat_id, "user", user_input)

    messages_to_send = build_messages_with_memory()

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(stream_reply(messages_to_send))
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
            })

            save_chat_message(st.session_state.current_chat_id, "assistant", answer)
        except Exception as e:
            st.error(f"Could not get a response from Ollama ({MODEL}): {e}")
