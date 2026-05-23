import PyPDF2

pdf_path = "data/resume_samples/sample.pdf"

with open(pdf_path, "rb") as file:
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text

text = text.lower()

print("\n===== TEXT CHECK =====\n")
print(text[:300])  # debug

skills = [
    "python", "java", "sql", "machine learning",
    "deep learning", "nlp", "data analysis",
    "pandas", "numpy", "tensorflow", "keras",
    "power bi", "excel"
]

found_skills = []

for skill in skills:
    if skill in text:   # 🔥 changed logic (IMPORTANT)
        found_skills.append(skill)

print("\n===== FOUND SKILLS =====")
print(found_skills)