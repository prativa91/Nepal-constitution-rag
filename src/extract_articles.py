
import pymupdf
import re
from collections import Counter

# 1. Open the Constitution PDF
pdf_path = "data/constitution.pdf"
doc = pymupdf.open(pdf_path)

# 2. Extract text from all PDF pages
full_text = "\n".join(
    page.get_text("text") for page in doc
)

# 3. TEMPORARY: Find all occurrences of Part 1
for match in re.finditer(r"भाग\s*[–-]\s*१", full_text):
    start = match.start()

    print("\n===== PART 1 FOUND =====")
    print(full_text[start:start + 500])


# 4. Find the beginning of Schedule 1
schedule_pattern = re.compile(
    r"(?m)^\s*अनुसूची[–\-]\s*१\s*$"
)

schedule_match = schedule_pattern.search(full_text)

if not schedule_match:
    raise ValueError("Schedule 1 boundary not found!")

# 5. Keep only the Constitution text before Schedule 1
constitution_text = full_text[:schedule_match.start()]


# 6. Detect article numbers
article_pattern = re.compile(
    r"(?m)^[ \t]*([०-९0-9]{1,3})(?:\.[ \t]*|[ \t]+)"
)

matches = list(article_pattern.finditer(constitution_text))

articles = []

for i, match in enumerate(matches):
    start = match.start()

    end = (
        matches[i + 1].start()
        if i + 1 < len(matches)
        else len(constitution_text)
    )

    articles.append({
        "article_number": match.group(1),
        "text": constitution_text[start:end].strip()
    })


# 7. Display total detected articles
print("\nTotal articles detected:", len(articles))


# 8. Inspect Article 158
for article in articles:
    if article["article_number"] == "१५८":
        print("\n===== ARTICLE 158 =====")
        print(article["text"])


# 9. Inspect Article 11
for article in articles:
    if article["article_number"] == "११":
        print("\n===== ARTICLE 11 =====")
        print(article["text"])


# 10. Display first and last detected article numbers
if articles:
    print("\nFirst article:", articles[0]["article_number"])
    print("Last article:", articles[-1]["article_number"])

    print("\nLast 10 detected article numbers:")
    print([a["article_number"] for a in articles[-10:]])


# 11. Convert Nepali digits into English numbers
def nepali_to_int(number):
    mapping = str.maketrans(
        "०१२३४५६७८९",
        "0123456789"
    )
    return int(number.translate(mapping))


# 12. Check missing article numbers
detected = {
    nepali_to_int(a["article_number"])
    for a in articles
}

expected = set(range(1, 309))

missing = sorted(expected - detected)

print("\nMissing article numbers:", missing)


# 13. Check duplicate article numbers
numbers = [
    nepali_to_int(a["article_number"])
    for a in articles
]

counts = Counter(numbers)

duplicates = {
    number: count
    for number, count in counts.items()
    if count > 1
}

print("Duplicate article numbers:", duplicates)


# 14. Inspect PDF pages 66 to 85
for page_num in range(65, 85):
    page_text = doc[page_num].get_text("text")

    print(f"\n===== PDF PAGE {page_num + 1} =====")
    print(page_text[:1500])
