
import re

INPUT_FILE = "data/constitution_ocr.txt"
OUTPUT_FILE = "data/constitution_cleaned.txt"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    text = file.read()

# Normalize Unicode characters
import unicodedata
text = unicodedata.normalize("NFC", text)

# Remove unwanted control characters
text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)

# Remove excessive spaces
text = re.sub(r"[ \t]+", " ", text)

# Remove excessive blank lines
text = re.sub(r"\n\s*\n+", "\n\n", text)

# Strip unnecessary whitespace
text = text.strip()

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    file.write(text)

print("OCR cleaning completed!")
print("Original characters:", len(open(INPUT_FILE, encoding="utf-8").read()))
print("Cleaned characters:", len(text))
print("Output:", OUTPUT_FILE)
