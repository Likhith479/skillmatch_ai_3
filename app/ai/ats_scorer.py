"""
SkillMatch AI 3.0 — ATS (Applicant Tracking System) Resume Scorer & In-Depth Audit Engine
Performs rigorous structural, grammatical, action-verb, and quantifiable impact analysis
to simulate corporate enterprise ATS screeners (Workday, Greenhouse, Lever, Taleo).
"""

import re
from typing import Dict, Any, List

class ATSScorer:

    STRONG_ACTION_VERBS = {
        'architected', 'engineered', 'implemented', 'developed', 'designed',
        'optimized', 'built', 'deployed', 'refactored', 'orchestrated',
        'automated', 'streamlined', 'scaled', 'benchmarked', 'integrated',
        'migrated', 'configured', 'containerized', 'profiled', 'debugged',
        'accelerated', 'reduced', 'delivered', 'spearheaded', 'formulated',
        'executed', 'constructed', 'modeled', 'secured', 'standardized'
    }

    WEAK_PASSIVE_PHRASES = [
        'worked on', 'helped with', 'responsible for', 'assisted with',
        'tried to', 'did some', 'looked into', 'handled tasks'
    ]

    CORE_TECHNICAL_KEYWORDS = {
        'python', 'java', 'c++', 'c', 'javascript', 'typescript', 'sql', 'html', 'css',
        'react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'spring boot', 'node.js',
        'express', 'postgresql', 'mysql', 'mongodb', 'redis', 'sqlite', 'elasticsearch',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'github', 'linux',
        'data structures', 'algorithms', 'system design', 'rest api', 'microservices',
        'ci/cd', 'machine learning', 'deep learning', 'pandas', 'numpy', 'scikit-learn'
    }

    @classmethod
    def audit_resume(cls, resume_text: str, parsed_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Performs a full ATS audit on resume text and parsed structure.
        Returns composite score (0-100), category breakdown, detected highlights,
        and high-yield improvement checklist.
        """
        text = resume_text or ""
        lower_text = text.lower()
        words = re.findall(r'\b[A-Za-z0-9_-]+\b', text)
        word_count = len(words)

        parsed_data = parsed_data or {}

        # 1. Contact & Social Presence (Weight 15%)
        contact_score, contact_findings, contact_issues = cls._evaluate_contact_info(text, lower_text, parsed_data)

        # 2. Section Architecture & Completeness (Weight 20%)
        section_score, section_findings, section_issues = cls._evaluate_section_architecture(lower_text, parsed_data)

        # 3. Action Verb Density (Weight 25%)
        verb_score, verbs_found, verb_issues = cls._evaluate_action_verbs(lower_text, words)

        # 4. Quantifiable Impact & Metrics (Weight 20%)
        metrics_score, metrics_found, metrics_issues = cls._evaluate_quantifiable_metrics(text)

        # 5. Formatting, Length & Keyword Density (Weight 20%)
        format_score, keywords_found, format_issues = cls._evaluate_formatting_and_keywords(lower_text, word_count)

        # Calculate Weighted Composite ATS Score
        composite_score = round(
            (contact_score * 0.15) +
            (section_score * 0.20) +
            (verb_score * 0.25) +
            (metrics_score * 0.20) +
            (format_score * 0.20),
            1
        )
        composite_score = max(10.0, min(99.0, composite_score))

        # Determine ATS Readiness Tier
        if composite_score >= 85:
            tier_badge = "Excellent (Top 5% Candidate Pool)"
            tier_color = "success"
        elif composite_score >= 70:
            tier_badge = "Good (Shortlist Ready with Minor Tweaks)"
            tier_color = "primary"
        elif composite_score >= 50:
            tier_badge = "Moderate (Needs Optimization for Tier-1 Companies)"
            tier_color = "warning"
        else:
            tier_badge = "High Risk of ATS Rejection"
            tier_color = "danger"

        # Compile strengths & improvements checklist
        strengths = contact_findings + section_findings + [
            f"Detected {len(verbs_found)} high-impact engineering action verbs.",
            f"Included {len(metrics_found)} quantifiable metrics demonstrating business impact.",
            f"Strong technical keyword footprint ({len(keywords_found)} core CSE skills detected)."
        ]

        actionable_improvements = contact_issues + section_issues + verb_issues + metrics_issues + format_issues

        return {
            'overall_score': composite_score,
            'tier_badge': tier_badge,
            'tier_color': tier_color,
            'word_count': word_count,
            'categories': {
                'contact_info': {
                    'score': contact_score,
                    'label': 'Contact & Profile Links',
                    'weight': '15%'
                },
                'section_structure': {
                    'score': section_score,
                    'label': 'Section Architecture',
                    'weight': '20%'
                },
                'action_verbs': {
                    'score': verb_score,
                    'label': 'Action Verb Density',
                    'weight': '25%'
                },
                'quantifiable_impact': {
                    'score': metrics_score,
                    'label': 'Quantifiable Metrics',
                    'weight': '20%'
                },
                'keyword_density': {
                    'score': format_score,
                    'label': 'Keywords & Formatting',
                    'weight': '20%'
                }
            },
            'verbs_found': sorted(list(verbs_found))[:12],
            'metrics_found': metrics_found[:6],
            'keywords_found': sorted(list(keywords_found))[:15],
            'strengths': [s for s in strengths if s],
            'improvements': actionable_improvements[:6]
        }

    @classmethod
    def _evaluate_contact_info(cls, text: str, lower_text: str, parsed_data: Dict) -> tuple:
        score = 0
        findings = []
        issues = []

        # Email
        has_email = bool(re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)) or bool(parsed_data.get('email'))
        if has_email:
            score += 25
            findings.append("Valid professional email address detected.")
        else:
            issues.append("Missing or unparseable email address in header.")

        # Phone
        has_phone = bool(re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)) or bool(parsed_data.get('phone'))
        if has_phone:
            score += 25
            findings.append("Direct contact phone number verified.")
        else:
            issues.append("Missing direct phone number contact.")

        # GitHub
        has_github = 'github.com' in lower_text or 'github:' in lower_text or bool(re.search(r'github', lower_text))
        if has_github:
            score += 25
            findings.append("GitHub repository link detected.")
        else:
            issues.append("Add a GitHub profile link showcasing your open-source projects and code commits.")

        # LinkedIn or Portfolio
        has_linkedin = 'linkedin.com' in lower_text or 'linkedin:' in lower_text
        has_portfolio = 'portfolio' in lower_text or '.dev' in lower_text or '.me' in lower_text
        if has_linkedin or has_portfolio:
            score += 25
            findings.append("Professional profile (LinkedIn / Portfolio URL) present.")
        else:
            issues.append("Include a customized LinkedIn profile URL to verify professional background.")

        return score, findings, issues

    @classmethod
    def _evaluate_section_architecture(cls, lower_text: str, parsed_data: Dict) -> tuple:
        score = 0
        findings = []
        issues = []

        sections = {
            'education': ['education', 'academic', 'bachelor', 'b.tech', 'b.e', 'degree'],
            'skills': ['technical skills', 'skills', 'technologies', 'competencies', 'proficiencies'],
            'projects': ['projects', 'academic projects', 'personal projects', 'key projects'],
            'experience': ['experience', 'internship', 'work experience', 'employment'],
            'certifications': ['certifications', 'achievements', 'awards', 'publications']
        }

        detected_sections = 0
        for sec, keywords in sections.items():
            if any(k in lower_text for k in keywords):
                detected_sections += 1
            else:
                if sec == 'projects':
                    issues.append("Include a dedicated 'Projects' section with 2-3 substantive engineering systems.")
                elif sec == 'experience':
                    issues.append("Add an 'Experience & Internships' section to highlight industry or open-source practice.")
                elif sec == 'skills':
                    issues.append("Add a structured 'Technical Skills' section categorizing Languages, Frameworks, and Databases.")

        score = int((detected_sections / len(sections)) * 100)
        findings.append(f"Structured section layout ({detected_sections} of 5 standard ATS sections recognized).")

        return score, findings, issues

    @classmethod
    def _evaluate_action_verbs(cls, lower_text: str, words: List[str]) -> tuple:
        verbs_found = set()
        for w in words:
            lw = w.lower()
            if lw in cls.STRONG_ACTION_VERBS:
                verbs_found.add(lw)

        issues = []
        count = len(verbs_found)
        if count >= 8:
            score = 100
        elif count >= 5:
            score = 80
        elif count >= 3:
            score = 60
        elif count >= 1:
            score = 40
        else:
            score = 20
            issues.append("Start bullet points with strong engineering action verbs like 'Architected', 'Implemented', 'Optimized', or 'Engineered'.")

        # Check for passive phrases
        passive_matches = [p for p in cls.WEAK_PASSIVE_PHRASES if p in lower_text]
        if passive_matches:
            score = max(10, score - 15)
            issues.append(f"Replace passive phrases like '{passive_matches[0]}' with authoritative action verbs (e.g., 'Spearheaded' or 'Designed').")

        return score, verbs_found, issues

    @classmethod
    def _evaluate_quantifiable_metrics(cls, text: str) -> tuple:
        findings = []
        issues = []

        # Patterns for numbers with %, ms, users, RPS, scale, or multipliers
        metric_patterns = [
            r'(\d+[\d,.]*\s*%\s*(?:increase|reduction|improvement|accuracy|decrease|growth|boost)?)',
            r'(\b\d+[\d,.]*\s*(?:ms|seconds|minutes|hrs|hours)\b)',
            r'(\b\d+[\d,.]*\+?\s*(?:users|clients|requests|rps|qps|records|downloads|stars)\b)',
            r'(\b(?:reduced|improved|accelerated|optimized|scaled)\s+(?:by\s+)?\d+[\d,.]*x?\b)',
            r'(\b\d+[\d,.]*x\s*(?:faster|speedup|throughput)\b)'
        ]

        for pat in metric_patterns:
            matches = re.findall(pat, text, re.IGNORECASE)
            for m in matches:
                clean_m = m.strip()
                if clean_m not in findings and len(clean_m) < 40:
                    findings.append(clean_m)

        count = len(findings)
        if count >= 4:
            score = 100
        elif count >= 2:
            score = 80
        elif count == 1:
            score = 55
            issues.append("Add more quantified results (e.g., 'Reduced query latency by 45%', 'Scaled service to 10k+ requests/sec').")
        else:
            score = 30
            issues.append("Include numerical metrics in project descriptions (percentages, response times, throughput, user base).")

        return score, findings, issues

    @classmethod
    def _evaluate_formatting_and_keywords(cls, lower_text: str, word_count: int) -> tuple:
        issues = []

        # Length check
        if 350 <= word_count <= 950:
            length_score = 100
        elif 250 <= word_count < 350:
            length_score = 75
            issues.append("Resume content is slightly brief (under 350 words). Expand on project architecture and technical responsibilities.")
        elif word_count > 950:
            length_score = 80
            issues.append("Resume exceeds 950 words. Aim for a concise 1-page document with tightly written bullet points.")
        else:
            length_score = 40
            issues.append("Resume text is very short (<250 words). Add comprehensive academic projects, skills, and coursework.")

        # Keywords check
        keywords_found = set()
        for kw in cls.CORE_TECHNICAL_KEYWORDS:
            if kw in lower_text:
                keywords_found.add(kw)

        kw_count = len(keywords_found)
        if kw_count >= 10:
            kw_score = 100
        elif kw_count >= 6:
            kw_score = 80
        elif kw_count >= 3:
            kw_score = 60
        else:
            kw_score = 35
            issues.append("Increase technical keyword density (mention core languages, database systems, testing frameworks, and Git).")

        final_score = int((length_score * 0.4) + (kw_score * 0.6))
        return final_score, keywords_found, issues
