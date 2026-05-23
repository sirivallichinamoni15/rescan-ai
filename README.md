# 🚀 RESCAN AI — Resume Intelligence System

## About This Project
RESCAN AI is something I built to understand how resumes can be analyzed using AI.  
It takes a resume, reads it using NLP, and gives insights like job role prediction, ATS score, missing skills, and overall job readiness.

Basically, it helps you understand "where you stand for a job" and what you need to improve.

##  What it does
- Upload your resume (PDF)
- Extracts text from it
- Detects skills using NLP
- Predicts suitable job role using ML
- Gives ATS score based on job description match
- Shows missing skills you should work on
- Gives AI-style feedback
- Generates a downloadable PDF report
- Has login/signup system for users
  
##  Tech I used
- Python  
- Streamlit (for UI)  
- Scikit-learn (for ML model)  
- NLP (TF-IDF, cosine similarity)  
- SQLite (for login system)  
- ReportLab (for PDF report)  
- Bcrypt (for password security)

## How to run this
-pip install -r requirements.txt
-streamlit run app.py
