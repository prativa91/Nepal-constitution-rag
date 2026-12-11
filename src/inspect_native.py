
import pymupdf

doc = pymupdf.open("data/constitution.pdf")

for page_num in [3, 4, 5, 6]:
    print(f"\n===== PDF PAGE {page_num + 1} =====")
    print(doc[page_num].get_text("text")[:3000])
