
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-base"

def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts, model):
    prefixed_texts = [
        "passage: " + text for text in texts
    ]

    embeddings = model.encode(
        prefixed_texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings.tolist()


if __name__ == "__main__":
    model = load_embedding_model()

    sample = ["The Constitution is the fundamental law of Nepal."]

    vectors = generate_embeddings(sample, model)

    print("Embedding generated successfully.")
    print("Dimension:", len(vectors[0]))
