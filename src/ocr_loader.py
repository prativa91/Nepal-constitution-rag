import pymupdf
import pytesseract
from PIL import Image

PDF_PATH = "data/constitution.pdf"
OUTPUT_PATH = "data/constitution_ocr.txt"

doc = pymupdf.open(PDF_PATH)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:

    for page_num, page in enumerate(doc, start=1):

        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(3, 3),
            alpha=False
        )

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples
        )

        text = pytesseract.image_to_string(
            image,
            lang="nep+eng"
        )

        file.write(f"\n\n===== PAGE {page_num} =====\n\n")
        file.write(text)

        print(f"Processed page {page_num}/{len(doc)}")

print("OCR completed!")