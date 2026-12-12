
import json
import re
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "data" / "constitution_english.pdf"
OUTPUT_PATH = BASE_DIR / "outputs" / "constitution_chunks.json"

OUTPUT_PATH.parent.mkdir(exist_ok=True)

# Matches headings such as:
# 1. Constitution as the fundamental law
# Article 1. Constitution as the fundamental law
ARTICLE_PATTERN = re.compile(
    r"^\s*(?:Article\s+)?(\d{1,3})[.)]\s+(.+?)\s*$",
    re.IGNORECASE
)

MAX_CHARS = 1800
OVERLAP = 200


def split_text(text, max_chars=MAX_CHARS, overlap=OVERLAP):
    paragraphs = [
        p.strip() for p in text.split("\n") if p.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""

            start = 0
            while start < len(paragraph):
                end = start + max_chars
                chunks.append(paragraph[start:end])
                start += max_chars - overlap

        elif len(current) + len(paragraph) + 1 <= max_chars:
            current += ("\n" if current else "") + paragraph

        else:
            chunks.append(current)
            current = paragraph

    if current:
        chunks.append(current)

    return chunks


def extract_articles():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    reader = PdfReader(str(PDF_PATH))

    articles = []
    current_article = None

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        for line in page_text.splitlines():
            line = line.strip()

            match = ARTICLE_PATTERN.match(line)

            if match:
                number = int(match.group(1))
                title = match.group(2).strip()

                # Article numbering starts at 1 and proceeds sequentially.
                expected = (
                    articles[-1]["article_number"] + 1
                    if articles else 1
                )

                if number == expected:
                    if current_article:
                        articles.append(current_article)

                    current_article = {
                        "article_number": number,
                        "title": title,
                        "page_number": page_number,
                        "text": line
                    }
                    continue

            if current_article:
                current_article["text"] += "\n" + line

    if current_article:
        articles.append(current_article)

    return articles


def create_chunks(articles):
    all_chunks = []

    for article in articles:
        article_number = article["article_number"]
        title = article["title"]

        # Include article heading in the text.
        body = article["text"]

        parts = split_text(body)

        for i, part in enumerate(parts):
            all_chunks.append({
                "id": f"article-{article_number}-chunk-{i}",
                "article_number": article_number,
                "title": title,
                "page_number": article["page_number"],
                "text": part
            })

    return all_chunks


if __name__ == "__main__":
    articles = extract_articles()
    chunks = create_chunks(articles)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)

    print("PDF extraction completed.")
    print("Articles detected:", len(articles))
    print("Chunks generated:", len(chunks))
    print("Saved to:", OUTPUT_PATH)

    if len(articles) < 250:
        print(
            "WARNING: Fewer articles than expected. "
            "Check the PDF heading format and extraction."
        )
