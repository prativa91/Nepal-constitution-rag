
from pathlib import Path

# Read the OCR text
text = Path("data/constitution_ocr.txt").read_text(encoding="utf-8")

# Find Page 4
marker = "===== PAGE 4 ====="
start = text.find(marker)

if start == -1:
    print("Page 4 not found.")
else:
    print(text[start:start + 5000])
