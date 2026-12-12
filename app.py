
import streamlit as st
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR / "src"))

st.set_page_config(
    page_title="Nepal Constitution Assistant",
    page_icon="📘",
    layout="wide"
)

from src.retriever import generate_answer


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


def select_question(question):
    st.session_state.pending_question = question


# ---------------- SUGGESTED QUESTIONS ----------------

suggested_questions = {
    "⚖️ Fundamental Rights": [
        "What does Article 18 say about equality?",
        "What are the fundamental rights guaranteed by the Constitution?",
        "What does Article 17 say about freedom?",
        "What are the rights of women under Article 38?"
    ],

    "🏛️ Federal Government": [
        "What are the powers of the President?",
        "What are the functions of the Prime Minister?",
        "What are the powers of the Federal Parliament?"
    ],

    "📜 Constitutional Provisions": [
        "What does Article 278 say about treaty-making powers?",
        "How can the Constitution of Nepal be amended?",
        "What does the Constitution say about sovereignty?"
    ],

    "⚖️ Judiciary": [
        "What are the functions of the Supreme Court?",
        "What does Article 20 say about rights relating to justice?"
    ]
}


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("📘 Nepal Constitution")

    st.caption("AI-powered constitutional assistant")

    st.divider()

    st.subheader("Explore Topics")

    for category, questions in suggested_questions.items():

        with st.expander(category):

            for question in questions:

                st.button(
                    question,
                    key=f"side_{question}",
                    use_container_width=True,
                    on_click=select_question,
                    args=(question,)
                )

    st.divider()

    st.subheader("About this project")

    st.markdown("""
    - **RAG:** Retrieval-Augmented Generation
    - **Database:** Pinecone
    - **LLM:** Gemini
    - **Embeddings:** Sentence Transformers
    """)

    if st.button(
        "🗑️ Clear conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()


# ---------------- MAIN HEADER ----------------

st.title("📘 Nepal Constitution Assistant")

st.caption(
    "Ask questions and explore the Constitution of Nepal "
    "through AI-powered document retrieval."
)

st.divider()


# ---------------- WELCOME SCREEN ----------------

if not st.session_state.messages:

    st.subheader("Welcome!")

    st.write(
        "Select a suggested question or type your own "
        "question about the Constitution."
    )

    for category, questions in suggested_questions.items():

        st.markdown(f"### {category}")

        columns = st.columns(2)

        for i, question in enumerate(questions):

            with columns[i % 2]:

                st.button(
                    question,
                    key=f"main_{category}_{i}",
                    use_container_width=True,
                    on_click=select_question,
                    args=(question,)
                )

    st.divider()


# ---------------- CHAT HISTORY ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ---------------- CHAT INPUT ----------------

typed_question = st.chat_input(
    "Ask anything about the Constitution of Nepal..."
)

question = (
    typed_question
    or st.session_state.pending_question
)

st.session_state.pending_question = None


# ---------------- GENERATE RESPONSE ----------------

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching the Constitution and generating an answer..."
        ):

            try:
                answer = generate_answer(question)

            except Exception as error:
                answer = f"An error occurred: {error}"

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()
