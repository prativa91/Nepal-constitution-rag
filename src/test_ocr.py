import pymupdf
import pytesseract
from PIL import Image

PDF_PATH = "data/constitution.pdf"

doc = pymupdf.open(PDF_PATH)

page = doc[2]

pix = page.get_pixmap(matrix=pymupdf.Matrix(3, 3))

image = Image.frombytes(
    "RGB",
    [pix.width, pix.height],
    pix.samples
)

text = pytesseract.image_to_string(image, lang="nep+eng")

print("OCR RESULT:\n")
print(text)