import pdfplumber

PDF_PATH = "data/constitution.pdf"

with pdfplumber.open(PDF_PATH) as pdf:
    print("Total pages:", len(pdf.pages))

    text = pdf.pages[2].extract_text()

    print("\nExtracted text:\n")
    print(text[:2000])