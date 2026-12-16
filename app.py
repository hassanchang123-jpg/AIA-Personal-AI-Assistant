import streamlit as st

from ai_brain import ask_ai
from memory import (
    initialize_database,
    get_history,
    get_chats,
    create_chat
)

from personal_memory import (
    initialize_personal_memory,
    get_personal_facts,
    get_personal_facts_with_ids,
    add_fact,
    update_fact,
    delete_fact
)


st.set_page_config(
    page_title="AIA | Personal AI Assistant",
    page_icon="🤖",
    layout="wide"
)

initialize_database()
initialize_personal_memory()


# Load the external AIA stylesheet
def load_custom_css():
    with open("static/style.css", "r") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True
        )

load_custom_css()

# Create or restore the active conversation
if "active_chat_id" not in st.session_state:
    existing_chats = get_chats()

    if existing_chats:
        st.session_state.active_chat_id = existing_chats[0][0]
    else:
        st.session_state.active_chat_id = create_chat()

# Sidebar
with st.sidebar:

    st.image("static/aia_robot.png", width=150)
    st.markdown(
        "<h2 style='text-align:center;color:#2563eb;'>AIA</h2>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center;color:#64748b;'>PERSONAL AI ASSISTANT</p>",
        unsafe_allow_html=True
    )
    st.caption("PERSONAL AI ASSISTANT")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Chat", "Personal Memory", "Settings"],
        format_func=lambda option: {
            "Chat": "💬  Chat",
            "Personal Memory": "🧠  Personal Memory",
            "Settings": "⚙️  Settings"
        }[option]
    )

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.active_chat_id = create_chat()
        st.rerun()

    if page == "Chat":

        st.markdown("### 💬 Chat History")

        chats = get_chats()

        for chat_id, title, created_at, updated_at in chats:

            if st.button(
                f"💬 {title}",
                key=f"chat_{chat_id}",
                use_container_width=True
            ):
                st.session_state.active_chat_id = chat_id
                st.rerun()

    facts = get_personal_facts()

    st.divider()
    st.markdown("### 🧠 Memory Overview")
    st.metric("Stored facts", len(facts))

    st.divider()
    st.caption("LOCAL AI SYSTEM")
    st.write("⚡ Qwen 2.5")
    st.write("🔗 Ollama")
    st.write("💾 SQLite")

# Chat page
if page == "Chat":

    hero_col, robot_col = st.columns([3, 1])

    with hero_col:
        st.markdown("""
        <div class="hero">
            <h1>Welcome to AIA</h1>
            <p>Your personal AI workspace. Ask questions, explore ideas and get things done.</p>
            <span class="status">● Local AI · Qwen 2.5</span>
        </div>
        """, unsafe_allow_html=True)

    with robot_col:
        st.image("static/aia_robot.png", width=180)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">AI MODEL</div>
            <div class="metric-value">Qwen 2.5</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">PERSONAL MEMORY</div>
            <div class="metric-value">{len(facts)} stored facts</div>
        </div>
        """, unsafe_allow_html=True)

    chat_id = st.session_state.active_chat_id
    history = get_history(limit=100, chat_id=chat_id)

    st.markdown("### Conversation")

    for role, message in history:
        with st.chat_message(role):
            st.write(message)

    if prompt := st.chat_input("Message AIA..."):

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("AIA is thinking..."):
                try:
                    answer = ask_ai(prompt, chat_id=chat_id)
                    st.write(answer)

                except Exception as error:
                    st.error(f"Something went wrong: {error}")

        st.rerun()


# Personal memory page
elif page == "Personal Memory":

    st.title("🧠 Personal Memory")
    st.caption("Manage the information AIA remembers about you.")

    facts = get_personal_facts_with_ids()

    # Add new personal fact
    st.markdown("### ➕ Add a New Fact")

    with st.form("add_memory_form"):
        new_category = st.text_input(
            "Category",
            placeholder="e.g. Profession, Education, Skills"
        )

        new_fact = st.text_area(
            "Personal Fact",
            placeholder="e.g. I am learning AI engineering"
        )

        add_button = st.form_submit_button("Save Fact")

        if add_button:
            if new_category.strip() and new_fact.strip():
                add_fact(
                    new_category.strip(),
                    new_fact.strip()
                )
                st.success("New personal fact added!")
                st.rerun()
            else:
                st.warning("Please complete both fields.")

    st.divider()

    # Display saved facts
    st.markdown("### 📚 Saved Personal Facts")

    if facts:
        for fact_id, category, fact in facts:
            with st.container(border=True):
                st.markdown(f"**{category}**")
                st.write(fact)
                st.caption(f"Memory ID: {fact_id}")
    else:
        st.info("No personal facts have been stored yet.")

    st.divider()

    # Edit existing fact
    st.markdown("### ✏️ Edit a Fact")

    if facts:
        fact_options = {
            f"{category}: {fact[:45]}": fact_id
            for fact_id, category, fact in facts
        }

        selected_label = st.selectbox(
            "Select a fact to edit",
            list(fact_options.keys()),
            key="edit_memory_select"
        )

        selected_id = fact_options[selected_label]

        selected_fact = next(
            item for item in facts if item[0] == selected_id
        )

        with st.form("edit_memory_form"):
            edited_category = st.text_input(
                "Category",
                value=selected_fact[1],
                key=f"edit_category_{selected_id}"
            )

            edited_fact = st.text_area(
                "Personal Fact",
                value=selected_fact[2],
                key=f"edit_fact_{selected_id}"
            )

            update_button = st.form_submit_button("Update Fact")

            if update_button:
                if edited_category.strip() and edited_fact.strip():
                    update_fact(
                        selected_id,
                        edited_category.strip(),
                        edited_fact.strip()
                    )
                    st.success("Personal fact updated!")
                    st.rerun()
                else:
                    st.warning("Both fields are required.")

    st.divider()

    # Delete existing fact
    st.markdown("### 🗑️ Delete a Fact")

    if facts:
        delete_options = {
            f"{category}: {fact[:45]}": fact_id
            for fact_id, category, fact in facts
        }

        delete_label = st.selectbox(
            "Select a fact to delete",
            list(delete_options.keys()),
            key="delete_memory_select"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this fact."
        )

        if st.button("Delete Selected Fact", type="primary"):
            if confirm_delete:
                delete_fact(delete_options[delete_label])
                st.success("Personal fact deleted!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")

# Settings page
elif page == "Settings":

    st.title("⚙️ Settings")
    st.caption("Your local AI system information.")

    st.markdown("### AI Configuration")
    st.write("**Assistant:** AIA")
    st.write("**Model:** Qwen 2.5")
    st.write("**AI Engine:** Ollama")
    st.write("**Memory Database:** SQLite")
    st.write("**Interface:** Streamlit")

    st.info("AIA runs locally using your Ollama installation.")
