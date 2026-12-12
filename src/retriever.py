
import os
from pathlib import Path
from dotenv import load_dotenv

import streamlit as st
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer
from google import genai


# ---------------- CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_secret(key):
    value = os.getenv(key)

    if not value:
        try:
            value = st.secrets.get(key)
        except Exception:
            value = None

    return value


PINECONE_API_KEY = get_secret("PINECONE_API_KEY")
GEMINI_API_KEY = get_secret("GEMINI_API_KEY")

if not PINECONE_API_KEY or not GEMINI_API_KEY:
    raise ValueError(
        "API keys missing. Configure .env locally "
        "or Streamlit Secrets during deployment."
    )


# ---------------- INITIALIZATION ----------------

INDEX_NAME = "nepal-constitution-english"
NAMESPACE = "constitution"

embedding_model = SentenceTransformer(
    "intfloat/multilingual-e5-base"
)

pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(INDEX_NAME)

client = genai.Client(api_key=GEMINI_API_KEY)


# ---------------- RETRIEVAL ----------------

def retrieve_documents(question, top_k=5):

    query_embedding = embedding_model.encode(
        ["query: " + question],
        normalize_embeddings=True
    )[0].tolist()

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        namespace=NAMESPACE
    )

    return results.matches


# ---------------- ANSWER GENERATION ----------------

def generate_answer(question):

    matches = retrieve_documents(question)

    if not matches:
        return (
            "No relevant information was found "
            "in the Constitution."
        )

    context = ""

    for match in matches:

        metadata = match.metadata or {}

        article = metadata.get(
            "article_number", "Unknown"
        )

        page = metadata.get(
            "page_number", "Unknown"
        )

        text = metadata.get("text", "")

        context += (
            f"\nArticle: {article}\n"
            f"Page: {page}\n"
            f"Content: {text}\n"
        )

    prompt = f"""
You are an assistant specializing in the Constitution of Nepal.

STRICT RULES:

1. Answer entirely in English.
2. Use only the retrieved constitutional material.
3. Mention article numbers whenever possible.
4. Explain in clear and simple English.
5. Do not invent constitutional provisions.
6. If the retrieved material does not contain the answer,
   clearly say that the information was not found.
7. If the question asks about multiple provisions,
   explain only the provisions supported by the context.
8. Do not confuse article numbers.

RETRIEVED CONSTITUTIONAL MATERIAL:

{context}

USER QUESTION:

{question}

Provide a clear, structured answer in English.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "system_instruction": (
                "You are an English-only Constitution of Nepal "
                "assistant. Always respond in English. "
                "Never use Nepali script."
            ),
            "temperature": 0.2
        }
    )

    return response.text or "Unable to generate an answer."


# ---------------- TERMINAL TEST ----------------

if __name__ == "__main__":

    print("Nepal Constitution RAG Assistant")

    while True:

        question = input(
            "\nAsk a question (type exit to stop): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            answer = generate_answer(question)

            print("\n===== ANSWER =====")
            print(answer)

        except Exception as error:
            print("Error:", error)
