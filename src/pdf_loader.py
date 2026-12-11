
import fitz

PDF_PATH = "data/constitution.pdf"

def extract_pdf(path):
    doc = fitz.open(path)

    pages = []

    for page_num, page in enumerate(doc):
        text = page.get_text("text")

        pages.append({
            "page_number": page_num + 1,
            "text": text
        })

    return pages


if __name__ == "__main__":
    pages = extract_pdf(PDF_PATH)

    print("Total pages:", len(pages))
    print("\nFirst page content:\n")
    print(pages[2]["text"][:2000])
