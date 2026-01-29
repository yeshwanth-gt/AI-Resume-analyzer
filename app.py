import streamlit as st
import PyPDF2
import docx
import spacy
import pandas as pd

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# -------------------------------
# Functions
# -------------------------------

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text

def extract_text_from_docx(file):
    doc = docx.Document(file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

def analyze_resume(text):
    doc = nlp(text)
    # Extract nouns and proper nouns as potential skills
    skills = [token.text for token in doc if token.pos_ in ["PROPN", "NOUN"]]
    return list(set(skills))  # remove duplicates

def calculate_score(extracted_skills, target_skills):
    matched = [skill for skill in target_skills if skill in extracted_skills]
    score = (len(matched) / len(target_skills)) * 100
    missing = [skill for skill in target_skills if skill not in extracted_skills]
    return score, matched, missing

# -------------------------------
# Streamlit UI
# -------------------------------

st.set_page_config(page_title="AI Resume Analyzer", layout="wide")
st.title("📄 AI Resume Analyzer")
st.write("Upload your resume to get ATS score, keyword analysis, and improvement suggestions.")

uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX)", type=["pdf", "docx"])

if uploaded_file:
    # Extract text
    if uploaded_file.type == "application/pdf":
        resume_text = extract_text_from_pdf(uploaded_file)
    else:
        resume_text = extract_text_from_docx(uploaded_file)

    st.subheader("📑 Extracted Resume Text")
    st.text_area("Resume Content", resume_text, height=300)

    # NLP analysis
    skills = analyze_resume(resume_text)

    st.subheader("🔍 Extracted Skills")
    st.write(", ".join(skills))

    # Target skills list (you can expand this)
    target_skills = ["Python", "Machine Learning", "NLP", "SQL", "Deep Learning", 
                     "Data Visualization", "Streamlit", "GitHub", "pandas", "scikit-learn"]

    # ATS score
    score, matched, missing = calculate_score(skills, target_skills)

    st.subheader("📊 ATS Score")
    st.metric("Score", f"{score:.2f}%")

    st.subheader("✅ Matched Skills")
    st.write(", ".join(matched) if matched else "No matched skills found.")

    st.subheader("❌ Missing Skills")
    st.write(", ".join(missing) if missing else "No missing skills!")

    # Visualization
    df = pd.DataFrame({
        "Skills": target_skills,
        "Present": [1 if skill in matched else 0 for skill in target_skills]
    })
    st.subheader("📈 Skills Presence Chart")
    st.bar_chart(df.set_index("Skills"))

    # Suggestions
    st.subheader("💡 Suggestions")
    if missing:
        st.write("Consider adding these skills to improve ATS compatibility:")
        for skill in missing:
            st.write(f"- {skill}")
    else:
        st.write("Your resume already covers all target skills! 🎉")