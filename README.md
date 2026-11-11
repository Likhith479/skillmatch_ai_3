# 🎯 SkillMatch AI 3.0
### AI-Powered Career Readiness, Corporate Matching & Skill Validation Platform

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**SkillMatch AI** is a free, comprehensive, and locally executable career readiness platform built specifically for Computer Science & Engineering students preparing for technical internships and campus placements.

---

## 🌟 Core System Modules

1. **📄 AI Resume Parser:** High-speed entity extraction of skills, education, and projects from raw PDF resumes using `PyMuPDF` (Fitz).
2. **🎯 Explainable AI Skill Matching:** Computes a transparent composite readiness score (0–100%) combining **TF-IDF Vectorization**, **Cosine Distance Similarity**, and weighted skill coverage.
3. **🏢 19 Verified Tech Employers & 129 Gateways:** Whitelist-audited corporate career portals for Flipkart, Swiggy, Razorpay, Zoho, TCS, Infosys, IBM, and more.
4. **🔍 AI Skill-Gap Analyzer:** Transparently categorizes student capabilities into **Matched**, **Weak**, and **Missing** with prioritized learning milestones.
5. **🔮 "What-If" Career Simulator:** Interactive sandbox that lets students simulate learning new technologies to watch their role match scores increase in real time.
6. **✍️ Evidence-Based Skill Validation:** In-browser Python coding sandbox and transactional in-memory SQL execution tests (Levels 1 to 5).
7. **🧭 Personalized Learning Roadmap:** Curated free courses, official documentation, and YouTube video tutorials.
8. **📑 Formal Academic Synopsis Report:** Built-in ISO A4 12-page synopsis report in PDF format ready for college presentation.

---

## 🚀 Live Cloud Deployment via Streamlit Community Cloud

This repository is ready for **1-click deployment** on [Streamlit Community Cloud](https://share.streamlit.io):

1. Fork or push this repository to your **GitHub** account.
2. Sign in to [share.streamlit.io](https://share.streamlit.io).
3. Click **"New app"**, select your repository:
   - **Main file path:** `streamlit_app.py`
   - **Branch:** `main`
4. Click **"Deploy!"** — Your app will be live 24/7 with a permanent, secure `*.streamlit.app` URL.

---

## 💻 Local Setup & Execution

### Option A: Run Streamlit Web Application
```bash
# Clone the repository
git clone https://github.com/<your-username>/skillmatch-ai.git
cd skillmatch-ai

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Launch Streamlit app
streamlit run streamlit_app.py
```
App will open automatically at: `http://localhost:8501`

### Option B: Run Flask Production Server
```bash
python run.py
```
Flask app will open at: `http://127.0.0.1:5050`

---

## 🏗️ Architecture & Tech Stack

* **Frontend:** Streamlit 1.35+, Bootstrap 5, HTML5/CSS3, Chart.js
* **Backend:** Python 3.13, Flask 3.1, SQLite 3, SQLAlchemy ORM
* **Machine Learning / NLP:** Scikit-Learn (TF-IDF & Cosine Similarity), PyMuPDF (Fitz Engine), NumPy
* **Testing:** Python `unittest` framework (17/17 automated tests passed)

---

## 📜 Academic Attribution
Developed as an undergraduate Mini Project / Capstone System in the Department of Computer Science & Engineering, Visvesvaraya Technological University (VTU), Batch 2026.
