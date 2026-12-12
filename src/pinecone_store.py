
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

from embeddings import load_embedding_model, generate_embeddings

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("PINECONE_API_KEY")

if not API_KEY:
    raise ValueError("PINECONE_API_KEY is missing.")

INDEX_NAME = "nepal-constitution-english"
NAMESPACE = "constitution"

CHUNKS_PATH = BASE_DIR / "outputs" / "constitution_chunks.json"

DIMENSION = 768
BATCH_SIZE = 50

pc = Pinecone(api_key=API_KEY)


def create_or_connect_index():
    existing_indexes = [
        item.name for item in pc.list_indexes()
    ]

    if INDEX_NAME not in existing_indexes:
        print("Creating Pinecone index...")

        pc.create_index(
            name=INDEX_NAME,
            dimension=DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )

        while INDEX_NAME not in [
            item.name for item in pc.list_indexes()
        ]:
            time.sleep(2)

    print("Connected to:", INDEX_NAME)
    return pc.Index(INDEX_NAME)


def upload_chunks():
    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("Total chunks:", len(chunks))

    model = load_embedding_model()
    index = create_or_connect_index()

    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts, model)

    for start in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[start:start + BATCH_SIZE]
        batch_embeddings = embeddings[start:start + BATCH_SIZE]

        records = []

        for chunk, embedding in zip(
            batch_chunks, batch_embeddings
        ):
            records.append({
                "id": chunk["id"],
                "values": embedding,
                "metadata": {
                    "article_number": chunk["article_number"],
                    "title": chunk["title"],
                    "page_number": chunk["page_number"],
                    "text": chunk["text"]
                }
            })

        index.upsert(
            vectors=records,
            namespace=NAMESPACE
        )

        print(
            f"Uploaded {min(start + BATCH_SIZE, len(chunks))}"
            f"/{len(chunks)}"
        )

    print("All chunks uploaded successfully!")


if __name__ == "__main__":
    upload_chunks()
