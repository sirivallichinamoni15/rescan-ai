import streamlit as st
import PyPDF2
import joblib
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import sqlite3
import bcrypt

# ================= SAAS AUTH =================

conn = sqlite3.connect("rescan.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")
conn.commit()

def signup(username, password):
    if not username or not password:
        return "Username/Password cannot be empty"

    c.execute("SELECT username FROM users WHERE username=?", (username,))
    if c.fetchone():
        return "User already exists"

    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    c.execute("INSERT INTO users VALUES (?, ?)", (username, hashed_password))
    conn.commit()
    return "Account created successfully"


def login(username, password):
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    data = c.fetchone()

    if not data:
        return False, "User not found"

    if bcrypt.checkpw(password.encode(), data[0]):
        return True, "Login successful"

    return False, "Incorrect password"


if "user" not in st.session_state:
    st.session_state.user = None


if not st.session_state.user:
    st.title("🔐 RESCAN AI Login")

    mode = st.radio("Choose", ["Login", "Signup"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if mode == "Signup":
        if st.button("Create Account"):
            st.info(signup(username, password))

    if mode == "Login":
        if st.button("Login"):
            success, msg = login(username, password)
            if success:
                st.session_state.user = username
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    st.stop()


# ================= MODEL LOAD =================
model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

st.set_page_config(page_title="RESCAN AI", layout="wide")

# ================= STYLE =================
st.markdown("""
<style>
.main {background: radial-gradient(circle at top, #050914, #0b1220); color:white;}
h1 {text-align:center; color:#00d4ff;}
</style>
""", unsafe_allow_html=True)

# ================= DATA =================
skills = [
    "python","sql","machine learning","deep learning","nlp",
    "pandas","numpy","tensorflow","keras","power bi","excel"
]

role_skills = {
    "Data Scientist": ["python","machine learning","pandas","numpy","sql","statistics"],
    "Data Analyst": ["sql","excel","power bi","data visualization"],
    "Data Engineer": ["python","sql","spark","etl","databases"],
    "BI Analyst": ["power bi","tableau","excel","sql"],
    "Business Analyst": ["sql","excel","communication","analysis"],
    "ML Engineer": ["python","machine learning","deep learning","tensorflow"],
    "AI Engineer": ["python","deep learning","nlp","pytorch"],
    "NLP Engineer": ["nlp","transformers","bert","python"],
    "Software Engineer": ["python","dsa","algorithms","system design"],
    "Backend Developer": ["python","flask","django","sql"],
    "DevOps Engineer": ["docker","kubernetes","aws","ci/cd"],
    "Cloud Engineer": ["aws","azure","cloud","linux"]
}

# ================= FUNCTIONS =================

def score_label(score):
    if score >= 80:
        return "🔥 Excellent"
    elif score >= 60:
        return "🟢 Good"
    elif score >= 40:
        return "🟡 Average"
    else:
        return "🔴 Weak"


def compute_ats_score(resume, jd):
    if not jd:
        return 0
    tfidf = TfidfVectorizer(stop_words="english")
    matrix = tfidf.fit_transform([resume, jd])
    return round(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100, 2)


def role_match(found):
    results = {}
    for role, req in role_skills.items():
        match = len([s for s in found if s in req])
        results[role] = round((match / len(req)) * 100, 2)
    return sorted(results.items(), key=lambda x: x[1], reverse=True)


def generate_pdf(pred_role, resume_score, ats_score, hire_score, found_skills, missing):
    file_name = "RESCAN_AI_Report.pdf"
    doc = SimpleDocTemplate(file_name)
    styles = getSampleStyleSheet()

    content = [
        Paragraph("RESCAN AI Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Role: {pred_role}", styles["Normal"]),
        Paragraph(f"Resume Score: {resume_score}", styles["Normal"]),
        Paragraph(f"ATS Score: {ats_score}", styles["Normal"]),
        Paragraph(f"Hire Score: {hire_score}", styles["Normal"]),
        Paragraph("Skills: " + ", ".join(found_skills), styles["Normal"]),
        Paragraph("Missing: " + (", ".join(missing) if missing else "None"), styles["Normal"]),
    ]

    doc.build(content)
    return file_name


# ================= MAIN =================

st.title("🚀 RESCAN AI — Resume Intelligence System")

uploaded = st.file_uploader("Upload Resume PDF", type=["pdf"])
jd = st.text_area("Paste Job Description")

if uploaded:

    reader = PyPDF2.PdfReader(uploaded)
    text = " ".join([p.extract_text() or "" for p in reader.pages]).lower()

    found_skills = [s for s in skills if s in text]

    resume_score = min(len(found_skills) * 10, 100)
    ats_score = compute_ats_score(text, jd)

    pred_role = model.predict(vectorizer.transform([text]))[0]

    missing = [s for s in role_skills.get(pred_role, []) if s not in found_skills]

    ranked_roles = role_match(found_skills)

    hire_score = round((resume_score * 0.5 + ats_score * 0.5), 2)

    # ================= DASHBOARD =================
    st.subheader("📊 Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Resume Score", f"{resume_score}/100")
        st.info(score_label(resume_score))

    with col2:
        st.metric("ATS Score", f"{ats_score}%")
        st.info(score_label(ats_score))

    with col3:
        st.metric("Hire Score", f"{hire_score}%")

    # ================= ROLE =================
    st.subheader("💼 Predicted Role")
    st.success(pred_role)

    # ================= ROLE MATCH =================
    st.subheader("🎯 Role Match Analysis")

    for role, score in ranked_roles:
        if score >= 70:
            st.success(f"{role} → {score}%")
        elif score >= 40:
            st.warning(f"{role} → {score}%")
        else:
            st.error(f"{role} → {score}%")

    # ================= SKILLS =================
    st.subheader("🧠 Detected Skills")
    st.write(", ".join(found_skills) if found_skills else "None")

    # ================= MISSING =================
    st.subheader("⚠ Missing Skills")
    st.write(", ".join(missing) if missing else "None")

    # ================= JOB RECOMMENDATION (ADDED BACK) =================
    st.subheader("💼 Job Recommendations")

    for role, req in role_skills.items():
        if any(s in found_skills for s in req):
            st.success(f"✔ {role} roles")

    # ================= AI FEEDBACK =================
    st.subheader("🤖 AI Feedback")

    if resume_score < 50:
        st.warning("Improve skills")
    if ats_score < 60:
        st.warning("Add ATS keywords")
    if hire_score > 75:
        st.success("Job Ready Profile")

    # ================= FINAL STATUS =================
    st.subheader("🎯 Final Status")

    if hire_score >= 80:
        st.success("Highly Recommended")
    elif hire_score >= 60:
        st.info("Good Candidate")
    else:
        st.warning("Needs Improvement")

    # ================= QUICK CHAT (ADDED BACK) =================
    st.subheader("💬 Quick Chat")

    q = st.text_input("Ask something")

    if q:
        q = q.lower()
        if "score" in q:
            st.info(f"{resume_score}/100 | ATS {ats_score}%")
        elif "skills" in q:
            st.info(", ".join(found_skills))
        elif "missing" in q:
            st.info(", ".join(missing))
        elif "job" in q:
            st.info(pred_role)
        else:
            st.info("Ask: score, skills, missing, job")

    # ================= PDF =================
    pdf_file = generate_pdf(
        pred_role,
        resume_score,
        ats_score,
        hire_score,
        found_skills,
        missing
    )

    st.markdown("---")
    st.subheader("📄 Download Report")

    with open(pdf_file, "rb") as f:
        st.download_button(
            "⬇ Download PDF",
            f,
            file_name="RESCAN_AI_Report.pdf"
        )

    st.success("Analysis Completed 🚀")