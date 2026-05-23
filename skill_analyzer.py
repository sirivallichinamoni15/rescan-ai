import PyPDF2

print("SCRIPT STARTED ✔")

pdf_path = "data/resume_samples/sample.pdf"

try:
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        text = ""

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text

    print("TEXT EXTRACTED ✔")

except Exception as e:
    print("ERROR:", e)
    exit()

text = text.lower()

skills = {
    "programming": ["python", "java", "c++"],
    "database": ["sql"],
    "ai_ml": ["machine learning", "deep learning", "nlp"],
    "data_tools": ["pandas", "numpy"]
}

found = {}
score = 0

for category, skill_list in skills.items():
    found[category] = []
    for skill in skill_list:
        if skill in text:
            found[category].append(skill)
            score += 10

print("\n===== SKILL BREAKDOWN =====")
print(found)

print("\n===== RESUME SCORE =====")
print(score, "/ 100")