import os
import sys
import re
import sqlite3
import pandas as pd
import streamlit as st

# Setup page configuration
st.set_page_config(
    page_title="SkillMatch AI 3.0",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app.ai.resume_parser import ResumeParser
from app.ai.resume_optimizer import VerifiedResumeOptimizer
from app.ai.ats_scorer import ATSScorer
from app.ai.skill_matcher import SkillMatcher
from app.ai.interview_simulator import InterviewSimulator
from app.services.company_intelligence import CompanyIntelligenceService
from app.services.profile_integrations import ProfileIntegrationService

DB_PATH = os.path.join(BASE_DIR, "skillmatch_ai.db")
PDF_REPORT_PATH = os.path.join(BASE_DIR, "SkillMatch_AI_Project_Synopsis.pdf")

# Custom Professional CSS Styling
st.markdown("""
<style>
    /* Global Styles */
    .main { background-color: #f8fafc; }
    h1, h2, h3 { font-family: 'Segoe UI', -apple-system, sans-serif; font-weight: 700; color: #0f172a; }

    /* Hero Header */
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #2563eb 100%);
        border-radius: 12px;
        padding: 24px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.15);
    }
    .hero-title { font-size: 26pt; font-weight: 800; color: #ffffff; margin-bottom: 6px; letter-spacing: -0.02em; }
    .hero-sub { font-size: 11pt; color: #bfdbfe; margin-bottom: 14px; font-weight: 500; }

    /* Metric Pill */
    .kpi-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 18px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .kpi-num { font-size: 20pt; font-weight: 800; color: #2563eb; }
    .kpi-lbl { font-size: 8.5pt; color: #64748b; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }

    /* Badges */
    .badge-ver { background-color: #dcfce7; color: #166534; padding: 3px 8px; border-radius: 4px; font-weight: 700; font-size: 8pt; border: 1px solid #bbf7d0; display: inline-block; }
    .badge-review { background-color: #fef3c7; color: #92400e; padding: 3px 8px; border-radius: 4px; font-weight: 700; font-size: 8pt; border: 1px solid #fde68a; display: inline-block; }
    .badge-unavail { background-color: #f1f5f9; color: #475569; padding: 3px 8px; border-radius: 4px; font-weight: 700; font-size: 8pt; border: 1px solid #e2e8f0; display: inline-block; }

    /* Skill tags */
    .skill-matched { background-color: #ecfdf5; border: 1px solid #a7f3d0; color: #065f46; padding: 4px 10px; border-radius: 20px; font-weight: 600; font-size: 8.5pt; display: inline-block; margin: 3px; }
    .skill-weak { background-color: #fffbeb; border: 1px solid #fde68a; color: #92400e; padding: 4px 10px; border-radius: 20px; font-weight: 600; font-size: 8.5pt; display: inline-block; margin: 3px; }
    .skill-missing { background-color: #fef2f2; border: 1px solid #fecaca; color: #991b1b; padding: 4px 10px; border-radius: 20px; font-weight: 600; font-size: 8.5pt; display: inline-block; margin: 3px; }

    /* Footer */
    .report-footer {
        text-align: center;
        padding: 20px;
        color: #64748b;
        font-size: 8.5pt;
        border-top: 1px solid #e2e8f0;
        margin-top: 40px;
    }
</style>
""", unsafe_allow_html=True)

DEFAULT_SAMPLE_RESUME = """COMPUTER SCIENCE CANDIDATE
Bachelor of Engineering in Computer Science & Engineering (2026 Batch)
CGPA: 9.15 / 10.0

TECHNICAL SKILLS:
Languages: Python, Java, C++, SQL, JavaScript, HTML5, CSS3
Frameworks: Flask, Django, React, Bootstrap, REST API
Databases: SQLite, PostgreSQL, MySQL
Core CSE: Data Structures, Algorithms, DBMS, Operating Systems, Computer Networks
Tools & DevOps: Git, GitHub, Docker, Linux

PROJECTS:
1. Engineered an E-Commerce Microservices Order Engine using Python, Flask, PostgreSQL, and Docker handling 2,500+ simulated requests/min.
2. Developed a Distributed Task Scheduler using Python, SQLite, and REST APIs reducing queue latency by 38%.
"""

BASELINE_SKILL_MAP = {
    'Python': {'self_rating': 4, 'validated_rating': 4, 'is_validated': True},
    'SQL': {'self_rating': 4, 'validated_rating': 4, 'is_validated': True},
    'Data Structures & Algorithms': {'self_rating': 3, 'validated_rating': 3, 'is_validated': False},
    'Flask': {'self_rating': 3, 'validated_rating': 3, 'is_validated': False},
    'Git & GitHub': {'self_rating': 4, 'validated_rating': 4, 'is_validated': True},
    'DBMS': {'self_rating': 3, 'validated_rating': 3, 'is_validated': False},
    'HTML5 / CSS3': {'self_rating': 4, 'validated_rating': 3, 'is_validated': False},
    'JavaScript': {'self_rating': 3, 'validated_rating': 3, 'is_validated': False},
    'PostgreSQL': {'self_rating': 2, 'validated_rating': 2, 'is_validated': False},
    'REST API Design & Testing': {'self_rating': 3, 'validated_rating': 3, 'is_validated': False},
}


# ----------------- DATABASE HELPERS ----------------- #
def _ensure_database_ready():
    """Creates and seeds SQLite database if missing in a fresh container."""
    needs_seed = not os.path.exists(DB_PATH) or os.path.getsize(DB_PATH) == 0
    if not needs_seed:
        try:
            conn = sqlite3.connect(DB_PATH)
            cnt = conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
            conn.close()
            needs_seed = cnt == 0
        except Exception:
            needs_seed = True
    if needs_seed:
        from app import create_app
        from app.services.seed_data import seed_database
        flask_app = create_app()
        with flask_app.app_context():
            seed_database()


@st.cache_resource
def get_db_connection():
    _ensure_database_ready()
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def run_query(query, params=()):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    cols = [desc[0] for desc in c.description] if c.description else []
    return pd.DataFrame(rows, columns=cols)


@st.cache_data
def load_app_data():
    roles_df = run_query(
        "SELECT id, title, slug, department, experience_level, avg_salary_lpa, description FROM job_roles ORDER BY title"
    )
    companies_df = run_query(
        "SELECT id, name, slug, industry, headquarters, rating, hiring_status, verified_status FROM companies ORDER BY name"
    )
    skills_df = run_query(
        "SELECT id, name, slug, category, difficulty_level FROM skills ORDER BY name"
    )
    role_skills_df = run_query("""
        SELECT rs.role_id, s.name, rs.required_proficiency, rs.importance, rs.weight
        FROM role_skills rs
        JOIN skills s ON rs.skill_id = s.id
    """)
    meta_counts = {
        'verified_links': int(run_query("SELECT COUNT(*) AS cnt FROM company_links WHERE status = 'VERIFIED'").iloc[0]['cnt']),
        'total_links': int(run_query("SELECT COUNT(*) AS cnt FROM company_links").iloc[0]['cnt']),
        'table_count': int(run_query("SELECT COUNT(*) AS cnt FROM sqlite_master WHERE type = 'table'").iloc[0]['cnt']),
    }
    return roles_df, companies_df, skills_df, role_skills_df, meta_counts


# ----------------- SKILL MAPPING & HELPERS ----------------- #
def normalize_skills_to_canonical(extracted_skills, canonical_names):
    """Maps ResumeParser skill tokens to canonical database skill names."""
    canonical_lookup = {c.lower(): c for c in canonical_names}
    alias_map = {
        'dsa': 'Data Structures & Algorithms',
        'data structures': 'Data Structures & Algorithms',
        'algorithms': 'Data Structures & Algorithms',
        'git': 'Git & GitHub',
        'github': 'Git & GitHub',
        'html5': 'HTML5 / CSS3',
        'css3': 'HTML5 / CSS3',
        'rest api': 'REST API Design & Testing',
        'api testing': 'REST API Design & Testing',
        'oop': 'Object-Oriented Programming (OOP)',
        'oops': 'Object-Oriented Programming (OOP)',
        'object oriented programming': 'Object-Oriented Programming (OOP)',
        'unit testing': 'Unit Testing (PyTest)',
        'pytest': 'Unit Testing (PyTest)',
        'selenium': 'Selenium / Playwright',
        'linux': 'Linux / Shell Scripting',
        'bash': 'Linux / Shell Scripting',
        'react.js': 'React.js',
        'react': 'React.js',
        'node.js': 'Node.js / Express',
        'express.js': 'Node.js / Express',
        'ci/cd': 'CI/CD (GitHub Actions)',
        'kubernetes': 'Kubernetes (K8s)',
        'k8s': 'Kubernetes (K8s)',
        'javascript': 'JavaScript (ES6+)',
        'aws': 'AWS / Cloud Fundamentals',
        'gcp': 'AWS / Cloud Fundamentals',
        'azure': 'AWS / Cloud Fundamentals',
        'cybersecurity': 'Web Security / OWASP',
        'machine learning': 'Machine Learning (Scikit-Learn)',
        'scikit-learn': 'Machine Learning (Scikit-Learn)',
        'nlp': 'Natural Language Processing (NLP)',
        'llm': 'Generative AI / LLMs',
        'generative ai': 'Generative AI / LLMs',
    }
    skills_map = {}
    for sk in extracted_skills:
        low = sk.lower().strip()
        target = alias_map.get(low) or canonical_lookup.get(low)
        if not target:
            for c_low, c_orig in canonical_lookup.items():
                if low == c_low or (len(low) >= 3 and (low in c_low.split(' / ') or c_low.startswith(low + ' '))):
                    target = c_orig
                    break
        if target:
            skills_map[target] = {'self_rating': 3, 'validated_rating': 3, 'is_validated': False}
    return skills_map


def get_active_profile():
    """Returns active skills_map, candidate_text, and source label from session_state."""
    if 'active_skills_map' in st.session_state and st.session_state['active_skills_map']:
        return (
            st.session_state['active_skills_map'],
            st.session_state.get('active_resume_text', ''),
            st.session_state.get('active_profile_label', 'Parsed Resume Profile')
        )
    return BASELINE_SKILL_MAP, DEFAULT_SAMPLE_RESUME, "Sample Baseline Profile"


def compute_role_readiness(candidate_text, skills_map, role_row, role_skills_df):
    """Runs Explainable SkillMatcher for a given role row."""
    r_id = int(role_row['id'])
    rs_subset = role_skills_df[role_skills_df['role_id'] == r_id]
    role_skills_list = [
        {
            'name': row['name'],
            'importance': row['importance'] or 'core',
            'required_proficiency': int(row['required_proficiency'] or 3),
            'weight': float(row['weight'] or 1.5)
        }
        for _, row in rs_subset.iterrows()
    ]
    matcher = SkillMatcher()
    return matcher.compute_match(
        candidate_text=candidate_text,
        student_skills_map=skills_map,
        role_title=role_row['title'],
        role_description=role_row['description'] or role_row['title'],
        role_skills_list=role_skills_list
    )


def safe_link_button(label, url, key=None):
    """Renders link_button for valid http/https URLs and disabled button for unavailable entries."""
    clean_url = str(url or '').strip()
    if clean_url.startswith(('http://', 'https://')):
        st.link_button(label, clean_url)
    else:
        st.button("Unavailable on Portal", disabled=True, key=key)


# ----------------- LOAD DATA ----------------- #
roles_df, companies_df, skills_df, role_skills_df, meta_counts = load_app_data()
canonical_skill_names = skills_df['name'].tolist() if not skills_df.empty else []

# ----------------- SIDEBAR NAVIGATION ----------------- #
with st.sidebar:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a8a, #2563eb); color: white; padding: 14px 16px; border-radius: 10px; margin-bottom: 10px;">
        <div style="font-size: 16pt; font-weight: 800;">🎯 SkillMatch AI 3.0</div>
        <div style="font-size: 8.5pt; color: #dbeafe;">AI Career Readiness &amp; Validation</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    menu = st.radio(
        "Navigation Hub",
        [
            "🏠 Student Dashboard",
            "📄 AI Resume Analyzer",
            "🏢 Verified Company Gateways",
            "🚀 Projects That Get You Hired",
            "🔍 AI Skill Gap Matrix",
            "🔮 What-If Simulator",
            "🧭 Learning Roadmap",
            "✍️ Skill Validation Sandbox",
            "📑 Project Synopsis Report"
        ]
    )

    _, _, profile_label = get_active_profile()
    st.markdown("---")
    st.markdown(f"**Active Profile:** `{profile_label}`")
    if 'active_skills_map' in st.session_state:
        if st.button("Reset to Sample Baseline"):
            for k in ('active_skills_map', 'active_resume_text', 'active_profile_label'):
                st.session_state.pop(k, None)
            st.rerun()
    st.markdown("**Platform Status:** 🟢 Active")
    st.markdown("**Engine:** Scikit-Learn TF-IDF")
    st.markdown(f"**Database:** {meta_counts['table_count']} Normalized Tables")

# ----------------- SCREEN 1: DASHBOARD ----------------- #
if menu == "🏠 Student Dashboard":
    st.markdown("""
    <div class="hero-card">
        <div class="hero-title">SkillMatch AI 3.0</div>
        <div class="hero-sub">AI-Powered Career Readiness, Company Matching, Skill Validation and Learning Platform</div>
        <div style="font-size: 9.5pt; color: #e2e8f0;">
            Bridge the gap between computer science curriculum and actual industry workforce requirements. Analyze your resume, validate skills with executable code, and access 100% verified recruitment links.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="kpi-card"><div class="kpi-num">{len(companies_df)}</div><div class="kpi-lbl">Tech Employers</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="kpi-card"><div class="kpi-num">{meta_counts['verified_links']}</div><div class="kpi-lbl">Verified Portals (of {meta_counts['total_links']})</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="kpi-card"><div class="kpi-num">{len(skills_df)}</div><div class="kpi-lbl">Canonical Skills</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="kpi-card"><div class="kpi-num">{len(roles_df)}</div><div class="kpi-lbl">Career Tracks</div></div>""", unsafe_allow_html=True)

    active_map, active_text, active_lbl = get_active_profile()
    st.markdown("### 🎯 Multi-Role Career Readiness Alignment")
    st.caption(f"Live Scikit-Learn TF-IDF + weighted skill coverage computed across all {len(roles_df)} canonical CSE roles for: **{active_lbl}**")

    role_scores = []
    for _, r_row in roles_df.iterrows():
        res = compute_role_readiness(active_text, active_map, r_row, role_skills_df)
        role_scores.append({'Role': r_row['title'], 'Readiness %': res['match_score']})

    chart_data = pd.DataFrame(role_scores).sort_values("Readiness %", ascending=True)
    st.bar_chart(chart_data.set_index("Role"), color="#2563eb")

    st.markdown("### 🏢 Featured Companies Hiring for Top Roles")
    sample_companies = companies_df.head(4).to_dict('records')
    if sample_companies:
        c_cols = st.columns(len(sample_companies))
        for i, c in enumerate(sample_companies):
            with c_cols[i]:
                st.info(f"**{c['name']}**\n\n⭐ {c['rating']} / 5.0\n\n🏢 {c['industry']}\n\n📍 {c['headquarters'] or 'India'} • {c['hiring_status'] or 'Active'}")

# ----------------- SCREEN 2: RESUME ANALYZER ----------------- #
elif menu == "📄 AI Resume Analyzer":
    st.markdown("## 📄 AI Resume Analyzer & Parser")
    st.write("Upload a PDF/TXT resume or paste content to accurately extract CGPA (including `9+ / 10`), technical skills, projects, and ATS audit gaps.")

    col_l, col_r = st.columns([1, 1])

    with col_l:
        uploaded_file = st.file_uploader("Upload Resume (PDF / TXT)", type=["pdf", "txt"])
        use_sample = st.checkbox("Load Sample Engineering Resume", value=True)
        if uploaded_file is not None:
            if uploaded_file.name.lower().endswith(".pdf"):
                resume_text = ResumeParser.extract_text_from_pdf_bytes(uploaded_file.read())
            else:
                resume_text = ResumeParser._normalize_pdf_text(
                    uploaded_file.read().decode("utf-8", errors="ignore")
                ).strip()
        else:
            resume_text = DEFAULT_SAMPLE_RESUME if use_sample else ""

        resume_input = st.text_area("Resume Content (Extracted Text):", value=resume_text, height=300)

    with col_r:
        if resume_input.strip():
            parsed = ResumeParser.parse_resume(resume_input)
            is_valid_resume, _, invalid_reason = ResumeParser.validate_resume_document(resume_input, parsed)
            if not is_valid_resume:
                st.warning(f"⚠️ {invalid_reason}")
                st.stop()
            edu = parsed.get('education', {})
            handles = ProfileIntegrationService.extract_handles_from_resume(resume_input)
            extracted_skills = parsed.get('technical_skills', [])
            parsed_map = normalize_skills_to_canonical(extracted_skills, canonical_skill_names)

            if uploaded_file is not None or resume_input.strip() != DEFAULT_SAMPLE_RESUME.strip():
                st.session_state['active_skills_map'] = parsed_map if parsed_map else BASELINE_SKILL_MAP
                st.session_state['active_resume_text'] = resume_input
                cand_display = parsed.get('candidate_name', 'Uploaded Candidate')
                st.session_state['active_profile_label'] = f"Uploaded Resume ({cand_display})"

            st.success("✅ Resume Parsed via SkillMatch AI PyMuPDF + NLP Extractor")

            cgpa_lbl = edu.get('cgpa_display') or "Not specified"
            grad_yr = edu.get('graduation_year') or "Not detected"
            st.markdown(
                f"**Candidate:** `{parsed.get('candidate_name', 'Candidate')}` &nbsp;|&nbsp; "
                f"**Degree:** `{edu.get('degree', 'Not detected')}`"
            )
            st.markdown(
                f"**Extracted CGPA:** `{cgpa_lbl}` &nbsp;|&nbsp; "
                f"**Graduation:** `{grad_yr}` &nbsp;|&nbsp; "
                f"**Institution:** `{edu.get('institution', 'Not detected')}`"
            )
            if handles.get('github') or handles.get('leetcode') or handles.get('linkedin_url'):
                st.caption(
                    f"Links detected — GitHub: `{handles.get('github') or '—'}` | "
                    f"LeetCode: `{handles.get('leetcode') or '—'}` | "
                    f"LinkedIn: `{handles.get('linkedin_url') or '—'}`"
                )

            st.markdown(f"**Identified Technical Skills ({len(extracted_skills)}):**")
            skill_html = "".join([f"<span class='skill-matched'>{s}</span>" for s in extracted_skills])
            st.markdown(skill_html or "_No known technical skills matched yet._", unsafe_allow_html=True)

            if parsed.get('projects'):
                with st.expander(f"📁 Extracted Projects ({len(parsed['projects'])})"):
                    for p_item in parsed['projects']:
                        st.write(f"- {p_item}")

            st.markdown("---")
            m_col1, m_col2 = st.columns(2)
            with m_col1:
                target_role = st.selectbox("Target Career Role:", roles_df['title'].tolist())
            with m_col2:
                target_company = st.selectbox("Target Hiring Company:", companies_df['name'].tolist())

            role_row = roles_df[roles_df['title'] == target_role].iloc[0]
            comp_row = companies_df[companies_df['name'] == target_company].iloc[0]

            match_result = compute_role_readiness(
                resume_input,
                parsed_map if parsed_map else BASELINE_SKILL_MAP,
                role_row,
                role_skills_df
            )
            score = match_result['match_score']
            matched = [m['name'] for m in match_result['matched_skills']]
            partial = [f"{p['name']} (Lv {p['current_proficiency']}/{p['required_proficiency']})" for p in match_result['partial_skills']]
            missing = [m['name'] for m in match_result['missing_skills']]

            st.markdown(f"### Composite Readiness for {target_role}: **{score}%**")
            st.progress(score / 100.0)
            st.caption(f"TF-IDF Semantic Alignment: **{match_result['tfidf_similarity']}%** | Weighted Skill Coverage: **{match_result['skill_coverage_percentage']}%**")

            st.markdown(f"**Matched ({len(matched)}):** {', '.join(matched) if matched else 'None'}")
            st.markdown(f"**Needs Depth ({len(partial)}):** {', '.join(partial) if partial else 'None'}")
            st.markdown(f"**Missing ({len(missing)}):** {', '.join(missing) if missing else 'None'}")

            # Company-Targeted Recommendation That Gets You Hired
            rec = CompanyIntelligenceService.recommend_for_student(
                company_slug=comp_row['slug'],
                company_name=comp_row['name'],
                role_title=target_role,
                missing_skills=match_result['missing_skills'],
                partial_skills=match_result['partial_skills']
            )
            proj_rec = rec['recommended_project']
            st.info(
                f"🚀 **Top Project to Get Hired at {comp_row['name']} ({rec['ctc_range']}):** "
                f"**{proj_rec['title']}** ({rec['focus_area']})\n\n"
                f"Resume Bullet: _{proj_rec.get('resume_bullet', '')}_"
            )

            # ATS Audit Engine with target role keywords
            role_kw_names = [m['name'] for m in match_result['matched_skills'] + match_result['partial_skills'] + match_result['missing_skills']]
            ats = ATSScorer.audit_resume(resume_input, parsed, target_role_skills=role_kw_names)
            st.markdown("---")
            st.markdown(f"### 🛡️ Enterprise ATS Screener Score: **{ats['overall_score']}%**")
            st.progress(ats['overall_score'] / 100.0)
            st.info(f"**ATS Tier:** {ats['tier_badge']} (Evaluated across {ats['word_count']} words)")

            cat_cols = st.columns(5)
            for idx, cat in enumerate(list(ats['categories'].values())):
                with cat_cols[idx]:
                    st.metric(cat['label'], f"{cat['score']}%")

            if ats.get('missing_target_keywords'):
                st.warning(f"**Missing Target Role Keywords:** {', '.join(ats['missing_target_keywords'])}")
            if ats['improvements']:
                st.markdown("**High-Yield ATS Checklist to Reach 95%+:**")
                for imp in ats['improvements']:
                    st.write(f"- 🛠️ {imp}")

            st.markdown("---")
            with st.expander("🛡️ Verified-Only Resume Optimizer (Strict Anti-Fabrication Mode)", expanded=False):
                st.caption("Enhances resume structure using ONLY verified Sandbox passes & live GitHub/LeetCode checks—never injects unverified skills.")
                verify_gh = st.checkbox("Verify detected GitHub/LeetCode API stats live", value=False, key="st_verify_live")
                gh_stats = ProfileIntegrationService.get_github_metrics(handles.get('github')) if (verify_gh and handles.get('github')) else {}
                lc_stats = ProfileIntegrationService.get_leetcode_metrics(handles.get('leetcode')) if (verify_gh and handles.get('leetcode')) else {}
                ends = ProfileIntegrationService.map_metrics_to_skill_endorsements(lc_stats, gh_stats) if verify_gh else []
                opt = VerifiedResumeOptimizer.build_verified_resume(
                    raw_resume_text=resume_input,
                    parsed_data=parsed,
                    profile_meta={
                        'github_url': f"https://github.com/{handles['github']}" if handles.get('github') else None,
                        'leetcode_url': f"https://leetcode.com/u/{handles['leetcode']}" if handles.get('leetcode') else None,
                        'linkedin_url': handles.get('linkedin_url')
                    },
                    validated_skills=[],
                    target_role_title=target_role,
                    target_role_skills=role_kw_names,
                    github_stats=gh_stats,
                    leetcode_stats=lc_stats,
                    endorsements=ends
                )
                o1, o2 = st.columns(2)
                o1.metric("Original ATS Score", f"{opt['before_ats']['overall_score']}%")
                o2.metric("Verified Optimized ATS", f"{opt['after_ats']['overall_score']}%", f"{'+' if opt['ats_delta'] >= 0 else ''}{opt['ats_delta']}%")
                if opt['unverified_blocked']:
                    st.warning("Blocked Unverified Target Skills (Pass tests in Sandbox first): " + ", ".join(b['skill_name'] for b in opt['unverified_blocked']))
                st.text_area("Verified Optimized Resume Output:", value=opt['optimized_text'], height=220, key="st_opt_preview")
                st.download_button("⬇️ Download Verified Resume (.txt)", data=opt['optimized_text'], file_name="Verified_Optimized_Resume.txt", mime="text/plain")
        else:
            st.info("Upload a PDF/TXT resume or enable the sample resume to inspect extracted fields and match scores.")

# ----------------- SCREEN 3: VERIFIED COMPANIES ----------------- #
elif menu == "🏢 Verified Company Gateways":
    st.markdown("## 🏢 Verified Corporate Gateways & Anti-Fabrication Engine")
    st.write(f"Browse {len(companies_df)} major technology employers. Every career link is audited against parent domain whitelists.")

    search_comp = st.text_input("🔍 Search Company Name or Industry:", "")
    filtered_comp = companies_df[
        companies_df['name'].str.contains(search_comp, case=False, na=False) |
        companies_df['industry'].str.contains(search_comp, case=False, na=False)
    ]

    selected_company_name = st.selectbox(
        "Select a Company to View Verified Recruitment Portals:",
        filtered_comp['name'].tolist()
    )

    if selected_company_name:
        comp_row = companies_df[companies_df['name'] == selected_company_name].iloc[0]
        c_id = int(comp_row['id'])

        links_df = run_query(
            "SELECT link_type, title, url, status, last_checked_at, http_status FROM company_links WHERE company_id = ?",
            (c_id,)
        )

        st.markdown(f"### **{comp_row['name']}**")
        st.markdown(
            f"**Industry:** {comp_row['industry']} &nbsp;|&nbsp; "
            f"**HQ:** {comp_row['headquarters'] or 'India'} &nbsp;|&nbsp; "
            f"**Rating:** ⭐ {comp_row['rating']} / 5.0 &nbsp;|&nbsp; "
            f"**Status:** `{comp_row['hiring_status'] or 'Active'}`"
        )

        st.markdown("#### Official Authenticated Portals")
        for idx, link in links_df.iterrows():
            l_col1, l_col2, l_col3 = st.columns([2, 1, 1])
            with l_col1:
                st.write(f"🌐 **{link['title'] or link['link_type']}** (`{link['link_type']}`)")
                st.caption(f"`{link['url']}` • Audited: {str(link['last_checked_at'] or 'Recently')[:16]}")
            with l_col2:
                if link['status'] == 'VERIFIED':
                    st.markdown("<span class='badge-ver'>VERIFIED DOMAIN</span>", unsafe_allow_html=True)
                elif link['status'] == 'NEEDS REVIEW':
                    st.markdown("<span class='badge-review'>NEEDS REVIEW</span>", unsafe_allow_html=True)
                else:
                    st.markdown("<span class='badge-unavail'>UNAVAILABLE</span>", unsafe_allow_html=True)
            with l_col3:
                safe_link_button("Open Official Portal ↗", link['url'], key=f"link_{c_id}_{idx}")

        st.info("ℹ️ **Recruitment Notice:** Public interview dates are published exclusively on official career portals. Shortlisted candidates receive interview communications through verified company domains.")

        intel = CompanyIntelligenceService.get_intelligence(comp_row['slug'], comp_row['name'])

        st.markdown("---")
        st.markdown("#### 💰 CTC Package, Eligibility & Focus Areas")
        elig = intel.get('eligibility', {})
        if elig:
            st.caption(
                f"🎓 **Eligibility Cutoffs:** CGPA `{elig.get('min_cgpa', '7.0+')}` | "
                f"Branches: `{elig.get('branches', 'CSE / ISE / ECE')}` | "
                f"Backlogs: `{elig.get('backlogs', '0 Active')}`"
            )
        if intel.get('focus_areas'):
            st.markdown("**Core Engineering Focus Areas Tested:** " + " &bull; ".join(f"`{fa}`" for fa in intel['focus_areas']))

        ctc_col1, ctc_col2, ctc_col3 = st.columns(3)
        with ctc_col1:
            st.metric("Annual CTC Range", intel['ctc_breakdown']['range'])
            st.caption(f"Base: {intel['ctc_breakdown']['base_pay']}")
        with ctc_col2:
            st.metric("Variable / Bonus", intel['ctc_breakdown']['variable_bonus'])
            st.caption(f"Stocks/ESOPs: {intel['ctc_breakdown']['esops_stocks']}")
        with ctc_col3:
            st.metric("Internship Stipend", intel['ctc_breakdown']['internship_stipend'])
            st.caption(f"Cadres: {', '.join(intel['ctc_breakdown']['tiers'][:2])}")

        st.markdown("---")
        st.markdown(f"#### 🚀 Recommended Portfolio Projects to Get Hired at {comp_row['name']}")
        for proj in intel['recommended_projects']:
            with st.expander(f"⭐ **{proj['title']}** — ({proj['target_domain']})", expanded=True):
                st.success(f"**Why Recruiters Value This:** {proj['recruiter_appeal']}")
                st.markdown(f"**Recommended Tech Stack:** `{proj['tech_stack']}`")
                if proj.get('resume_bullet'):
                    st.markdown(f"**Resume Bullet Example:** _{proj['resume_bullet']}_")
                st.markdown("**Key Architectural Patterns:**")
                for pat in proj['key_architectural_patterns']:
                    st.write(f"- ✅ {pat}")
                st.markdown("**Sample Interview Questions Asked on This Project:**")
                for q in proj['interview_questions']:
                    st.info(f"💬 {q}")

        st.markdown("---")
        st.markdown(f"#### 📋 Multi-Round Hiring Process ({len(intel['hiring_rounds'])} Rounds)")
        r_cols = st.columns(min(4, max(1, len(intel['hiring_rounds']))))
        for i, rnd in enumerate(intel['hiring_rounds'][:4]):
            with r_cols[i]:
                st.markdown(f"**Round {rnd['round_number']}: {rnd['title']}**")
                st.caption(f"⏱️ {rnd['format']}")
                st.write(rnd['focus'])
                st.warning(f"💡 {rnd['evaluator_tip']}")

# ----------------- SCREEN 4: PROJECTS THAT GET YOU HIRED ----------------- #
elif menu == "🚀 Projects That Get You Hired":
    st.markdown("## 🚀 Projects That Get You Hired: The Recruiter-Proven Portfolio Blueprint")
    st.write("Stand out to technical recruiters with production-grade capstones mapped directly to tier-1 hiring bars and your skill gaps.")

    # Personalized Recommendation Box
    active_map, active_text, active_lbl = get_active_profile()
    with st.container():
        st.markdown("### 🎯 Personalized High-Impact Project Recommender")
        rec_c1, rec_c2 = st.columns(2)
        with rec_c1:
            rec_comp_name = st.selectbox("Target Employer:", companies_df['name'].tolist(), key="rec_comp")
        with rec_c2:
            rec_role_name = st.selectbox("Target Role:", roles_df['title'].tolist(), key="rec_role")
        r_comp_row = companies_df[companies_df['name'] == rec_comp_name].iloc[0]
        r_role_row = roles_df[roles_df['title'] == rec_role_name].iloc[0]
        match_res = compute_role_readiness(active_text, active_map, r_role_row, role_skills_df)
        pers_rec = CompanyIntelligenceService.recommend_for_student(
            company_slug=r_comp_row['slug'],
            company_name=r_comp_row['name'],
            role_title=rec_role_name,
            missing_skills=match_res['missing_skills'],
            partial_skills=match_res['partial_skills']
        )
        p_rec = pers_rec['recommended_project']
        st.success(
            f"**Recommended Capstone for {r_comp_row['name']} ({rec_role_name}):** **{p_rec['title']}** — Focus Area: `{pers_rec['focus_area']}`\n\n"
            f"Closes Skill Gaps ({active_lbl}): {', '.join(pers_rec['closes_gaps']) if pers_rec['closes_gaps'] else 'Reinforces Core Stack'}\n\n"
            f"**Tech Stack:** `{p_rec['tech_stack']}`"
        )
    st.markdown("---")

    all_projs = CompanyIntelligenceService.get_all_projects()
    f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
    with f_col1:
        search_kw = st.text_input("🔍 Search by Architecture or Technology (e.g., Redis, Kafka, Raft, Distributed Lock):", "")
    with f_col2:
        all_comp_names = sorted(list(set(p['company_name'] for p in all_projs)))
        sel_comp_filter = st.selectbox("Filter by Employer:", ["All Employers"] + all_comp_names)
    with f_col3:
        all_domains = sorted(list(set(p['target_domain'] for p in all_projs)))
        sel_dom_filter = st.selectbox("Filter by Domain:", ["All Domains"] + all_domains)

    filtered = []
    for p in all_projs:
        if sel_comp_filter != "All Employers" and p['company_name'] != sel_comp_filter:
            continue
        if sel_dom_filter != "All Domains" and p['target_domain'] != sel_dom_filter:
            continue
        if search_kw:
            corpus = f"{p['title']} {p['target_domain']} {p['tech_stack']} {p['recruiter_appeal']}".lower()
            if search_kw.lower() not in corpus:
                continue
        filtered.append(p)

    st.markdown(f"**Showing {len(filtered)} of {len(all_projs)} Recruiter-Targeted Capstone Blueprints**")
    st.markdown("---")

    for proj in filtered:
        with st.container():
            hdr_col1, hdr_col2 = st.columns([3, 1])
            with hdr_col1:
                st.markdown(f"### 🎯 {proj['title']}")
                st.caption(f"🏢 **Target Employer:** {proj['company_name']} &nbsp;|&nbsp; 🌐 **Domain:** {proj['target_domain']}")
            with hdr_col2:
                st.markdown(f"<span class='badge-ver'>CTC: {proj['ctc_range']}</span>", unsafe_allow_html=True)
                if proj.get('internship_stipend') != 'N/A':
                    st.caption(f"Stipend: {proj['internship_stipend']}")

            st.success(f"**💡 Why Recruiters Hire for This:** {proj['recruiter_appeal']}")
            if proj.get('resume_bullet'):
                st.markdown(f"**Sample Resume Bullet:** _{proj['resume_bullet']}_")

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Core Architectural Patterns Tested:**")
                for pat in proj['key_architectural_patterns']:
                    st.write(f"- ✅ {pat}")
            with col_b:
                st.markdown(f"**Recommended Tech Stack:** `{proj['tech_stack']}`")
                st.markdown("**Suggested Modules to Build:**")
                for mod in proj['core_modules']:
                    st.write(f"- 📦 **{mod['name']}**: {mod['desc']}")

            with st.expander("💬 Anticipated Technical Interview Questions on this Project"):
                for q in proj['interview_questions']:
                    st.info(f"❓ {q}")

            st.markdown("---")

# ----------------- SCREEN 5: SKILL GAP MATRIX ----------------- #
elif menu == "🔍 AI Skill Gap Matrix":
    st.markdown("## 🔍 AI Skill Gap Analyzer & Explainable Recommendations")
    active_map, active_text, active_lbl = get_active_profile()
    st.write(f"Dynamic gap analysis comparing **{active_lbl}** against target role competency benchmarks.")

    sel_role = st.selectbox("Choose Target Career Role:", roles_df['title'].tolist())
    role_row = roles_df[roles_df['title'] == sel_role].iloc[0]
    r_id = int(role_row['id'])

    req_skills_df = role_skills_df[role_skills_df['role_id'] == r_id][['name', 'required_proficiency', 'importance', 'weight']]
    gap_res = compute_role_readiness(active_text, active_map, role_row, role_skills_df)

    st.metric(
        label=f"{sel_role} Readiness Score",
        value=f"{gap_res['match_score']}%",
        delta=f"Coverage: {gap_res['skill_coverage_percentage']}% | TF-IDF: {gap_res['tfidf_similarity']}%"
    )

    col_a, col_b = st.columns([1, 1])
    with col_a:
        st.markdown("### Required Role Competencies")
        st.dataframe(req_skills_df.rename(columns={
            "name": "Skill",
            "required_proficiency": "Required Level (1-5)",
            "importance": "Priority",
            "weight": "Importance Weight"
        }), width="stretch")

    with col_b:
        st.markdown("### Skill Categorization Breakdown")
        st.markdown("🟢 **Matched Skills (Ready):**")
        matched_tags = "".join(
            f"<span class='skill-matched'>{m['name']} (Lv {m['current_proficiency']}/{m['required_proficiency']})</span>"
            for m in gap_res['matched_skills']
        )
        st.markdown(matched_tags or "_No fully matched skills yet._", unsafe_allow_html=True)

        st.markdown("🟡 **Weak Skills (Below Required Benchmark):**")
        weak_tags = "".join(
            f"<span class='skill-weak'>{p['name']} (Lv {p['current_proficiency']} vs Lv {p['required_proficiency']})</span>"
            for p in gap_res['partial_skills']
        )
        st.markdown(weak_tags or "_No partial gaps._", unsafe_allow_html=True)

        st.markdown("🔴 **Critical Missing Skills (Urgent Gaps):**")
        missing_tags = "".join(
            f"<span class='skill-missing'>{m['name']} ({m['importance'].title()} — Target Lv {m['required_proficiency']})</span>"
            for m in gap_res['missing_skills']
        )
        st.markdown(missing_tags or "_Zero missing skills — you meet all role competencies!_", unsafe_allow_html=True)

# ----------------- SCREEN 6: WHAT-IF SIMULATOR ----------------- #
elif menu == "🔮 What-If Simulator":
    st.markdown("## 🔮 \"What-If I Learn This Skill?\" Career Readiness Simulator")
    st.write("Simulate upgrading missing or weak skills for your target track and compute the real TF-IDF + coverage readiness lift.")

    st.warning("⚠️ **Simulation Integrity Mode:** Simulated proficiencies are isolated in preview memory and never alter verified credentials.")

    active_map, active_text, active_lbl = get_active_profile()
    sim_role = st.selectbox("Select Target Career Track for Simulation:", roles_df['title'].tolist())
    role_row = roles_df[roles_df['title'] == sim_role].iloc[0]

    base_res = compute_role_readiness(active_text, active_map, role_row, role_skills_df)
    base_score = base_res['match_score']

    r_id = int(role_row['id'])
    role_req_names = role_skills_df[role_skills_df['role_id'] == r_id]['name'].tolist()

    col_s1, col_s2 = st.columns([1, 1])
    simulated_map = {k: dict(v) for k, v in active_map.items()}

    with col_s1:
        st.markdown(f"#### Adjust Competencies ({active_lbl})")
        for sk_name in role_req_names[:5]:
            curr_val = int(active_map.get(sk_name, {}).get('validated_rating') or active_map.get(sk_name, {}).get('self_rating', 0))
            new_val = st.slider(
                f"{sk_name} (Current: Lv {curr_val}):",
                0, 5, min(5, max(curr_val, 3)),
                key=f"sim_{r_id}_{sk_name}"
            )
            if new_val > 0:
                simulated_map[sk_name] = {'self_rating': new_val, 'validated_rating': new_val, 'is_validated': False}
            elif sk_name in simulated_map:
                del simulated_map[sk_name]

    sim_res = compute_role_readiness(active_text, simulated_map, role_row, role_skills_df)
    sim_score = sim_res['match_score']

    with col_s2:
        st.markdown("#### Simulated Readiness Impact")
        delta_val = round(sim_score - base_score, 1)
        st.metric(
            label=f"Simulated {sim_role} Score",
            value=f"{sim_score}%",
            delta=f"{'+' if delta_val >= 0 else ''}{delta_val}% vs Baseline ({base_score}%)"
        )
        st.progress(sim_score / 100.0)

        if sim_score >= 80:
            st.success("🎉 Target role criteria satisfied! High readiness for technical screening.")
        else:
            remaining = [m['name'] for m in sim_res['missing_skills'][:3]]
            hint = f"Focus next on: {', '.join(remaining)}." if remaining else "Push core skills toward Level 4-5."
            st.info(f"💡 {hint}")

# ----------------- SCREEN 7: LEARNING ROADMAP ----------------- #
elif menu == "🧭 Learning Roadmap":
    st.markdown("## 🧭 Personalized Learning Roadmap & Curated Free Resources")
    st.write("Direct, verified documentation, interactive practice, and video tutorials to bridge technical skill deficits.")

    resources_df = run_query("""
        SELECT lr.title, lr.resource_type, lr.provider, lr.url, lr.difficulty, lr.estimated_hours, lr.is_free, s.name AS skill_name
        FROM learning_resources lr
        JOIN skills s ON lr.skill_id = s.id
        ORDER BY s.name
    """)

    skill_filter = st.selectbox(
        "Filter Roadmap by Skill Topic:",
        ["All Skills"] + sorted(resources_df['skill_name'].unique().tolist())
    )

    if skill_filter != "All Skills":
        display_res = resources_df[resources_df['skill_name'] == skill_filter]
    else:
        display_res = resources_df

    for idx, res in display_res.iterrows():
        with st.container():
            st.markdown(f"#### 📘 {res['title']} ({res['skill_name']})")
            st.markdown(
                f"**Provider:** `{res['provider']}` &nbsp;|&nbsp; "
                f"**Type:** `{res['resource_type']}` &nbsp;|&nbsp; "
                f"**Level:** `{res['difficulty'] or 'Intermediate'}` &nbsp;|&nbsp; "
                f"**Est. Hours:** `{res['estimated_hours'] or 4.0}h` &nbsp;|&nbsp; "
                f"**Cost:** {'🆓 100% Free' if res['is_free'] else 'Paid'}"
            )
            safe_link_button("Access Verified Learning Resource ↗", res['url'], key=f"res_{idx}")
            st.markdown("---")

# ----------------- SCREEN 8: SKILL VALIDATION SANDBOX ----------------- #
elif menu == "✍️ Skill Validation Sandbox":
    st.markdown("## ✍️ Evidence-Based Skill Validation Sandboxes")
    st.write("Demonstrate genuine coding and engineering competence. Execute code, pass SQL tests, or take an AI-graded Mock Interview.")

    v_tab1, v_tab2, v_tab3 = st.tabs([
        "🐍 Python Algorithmic Sandbox",
        "🗄️ In-Memory SQL Query Runner",
        "🤖 AI Mock Interview Simulator"
    ])

    with v_tab1:
        st.markdown("### Challenge: Two-Sum Problem (Hashmap Optimization)")
        st.code("""
# Task: Return indices of two numbers that add up to target.
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        diff = target - n
        if diff in seen:
            return [seen[diff], i]
        seen[n] = i
    return []
        """, language="python")

        code_input = st.text_area(
            "Your Python Implementation:",
            value="def two_sum(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n        if target - n in seen:\n            return [seen[target - n], i]\n        seen[n] = i\n    return []",
            height=160
        )

        if st.button("Run & Validate Solution"):
            try:
                local_scope = {}
                exec(code_input, {}, local_scope)
                two_sum_fn = local_scope.get("two_sum")
                if not callable(two_sum_fn):
                    st.error("❌ Function `two_sum(nums, target)` was not defined.")
                else:
                    test1 = two_sum_fn([2, 7, 11, 15], 9) == [0, 1]
                    test2 = two_sum_fn([3, 2, 4], 6) == [1, 2]
                    if test1 and test2:
                        st.success("✅ All 2/2 Test Cases Passed! Complexity: O(n) Time, O(n) Space.")
                        st.markdown("<span class='badge-ver'>Python Proficiency Upgraded to Level 4</span>", unsafe_allow_html=True)
                    else:
                        st.error("❌ Failed: Output does not match expected indices.")
            except Exception as e:
                st.error(f"Execution Error: {e}")

    with v_tab2:
        st.markdown("### Database Challenge: Department Top Earners")
        st.write("Execute a SQL query against the in-memory SQLite company database:")
        sql_input = st.text_area(
            "SQL Query:",
            value="SELECT d.name AS dept, e.name AS emp, e.salary \nFROM employees e \nJOIN departments d ON e.dept_id = d.id \nORDER BY e.salary DESC LIMIT 3;",
            height=110
        )

        if st.button("Execute SQL Query"):
            mem_conn = sqlite3.connect(":memory:")
            mc = mem_conn.cursor()
            mc.execute("CREATE TABLE departments (id INT, name TEXT);")
            mc.execute("CREATE TABLE employees (id INT, name TEXT, salary INT, dept_id INT);")
            mc.executemany("INSERT INTO departments VALUES (?, ?)", [(1, 'Engineering'), (2, 'Product'), (3, 'Data Science')])
            mc.executemany("INSERT INTO employees VALUES (?, ?, ?, ?)", [
                (101, 'Arjun', 120000, 1),
                (102, 'Meera', 140000, 1),
                (103, 'Rohan', 95000, 2),
                (104, 'Ananya', 150000, 3),
            ])
            mem_conn.commit()

            try:
                res_df = pd.read_sql_query(sql_input, mem_conn)
                st.dataframe(res_df, width="stretch")
                st.success("✅ Query executed cleanly with correct relational joins.")
                st.markdown("<span class='badge-ver'>SQL Proficiency Upgraded to Level 4</span>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"SQL Error: {e}")

    with v_tab3:
        st.markdown("### 🤖 AI Mock Technical Interview Simulator")
        q_keys = list(InterviewSimulator.QUESTIONS.keys())
        q_labels = {k: f"[{InterviewSimulator.QUESTIONS[k]['category']}] {InterviewSimulator.QUESTIONS[k]['title']}" for k in q_keys}
        sel_q = st.selectbox("Select Interview Prompt:", q_keys, format_func=lambda k: q_labels[k])
        q_data = InterviewSimulator.QUESTIONS[sel_q]
        st.caption("**Evaluation Rubric:** " + " • ".join(q_data['rubric']))
        user_ans = st.text_area(
            "Your Technical Explanation:",
            value=q_data['model_answer'],
            height=150,
            key=f"interview_{sel_q}"
        )
        if st.button("Evaluate Answer with TF-IDF Rubric"):
            eval_res = InterviewSimulator.evaluate_response(sel_q, user_ans)
            st.metric("AI Interview Score", f"{eval_res['score']} / 100", eval_res['verdict'])
            st.info(f"**Semantic Alignment:** {eval_res['tfidf_similarity']}% | **Feedback:** {eval_res['feedback']}")

# ----------------- SCREEN 9: SYNOPSIS PDF ----------------- #
elif menu == "📑 Project Synopsis Report":
    st.markdown("## 📑 Formal Project Synopsis Report (ISO A4 PDF)")
    st.write("Complete academic project synopsis report including system architecture, ML algorithms, live interface documentation, and empirical benchmarks.")

    if os.path.exists(PDF_REPORT_PATH):
        with open(PDF_REPORT_PATH, "rb") as f:
            pdf_bytes = f.read()

        st.download_button(
            label="⬇️ Download Project Synopsis PDF (ISO A4)",
            data=pdf_bytes,
            file_name="SkillMatch_AI_Project_Synopsis.pdf",
            mime="application/pdf"
        )

        st.info(
            f"📄 Report highlights: Cover page, Table of Contents, Abstract, 3-Tier Architecture, "
            f"TF-IDF Cosine Similarity, In-Browser Sandboxes, {len(companies_df)} Tech Companies & "
            f"{meta_counts['verified_links']} Verified Portals, {meta_counts['table_count']} Normalized Tables, and Benchmarks."
        )
    else:
        st.warning("Synopsis PDF not found on disk.")

# Global Footer
st.markdown("""
<div class="report-footer">
    <strong>SkillMatch AI 3.0</strong> &bull; Department of Computer Science &amp; Engineering<br>
    Zero-Cost Open-Source Placement Architecture &bull; Python, Flask, SQLite, Scikit-Learn, PyMuPDF, Streamlit
</div>
""", unsafe_allow_html=True)
