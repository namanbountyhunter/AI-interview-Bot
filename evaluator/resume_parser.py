import pdfplumber

SKILLS_DB = [
    "python", "java", "c++",
    "machine learning", "ml", "deep learning",
    "flask", "django", "react", "node",
    "sql", "mysql", "mongodb",
    "nlp", "data structures", "algorithms",
    "tensorflow", "pytorch"
]

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t.lower()
    return text


def extract_skills(text):
    skills_found = []
    for skill in SKILLS_DB:
        if skill in text:
            skills_found.append(skill)
    return list(set(skills_found))