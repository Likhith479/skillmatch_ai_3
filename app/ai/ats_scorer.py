"""
SkillMatch AI 3.0 — ATS (Applicant Tracking System) Resume Scorer & Audit Engine
Performs structural, grammatical, action-verb, quantifiable impact, and role-keyword analysis
to simulate corporate enterprise ATS screeners (Workday, Greenhouse, Lever, Taleo).
"""

import re
from typing import Dict, Any, List, Optional


class ATSScorer:
    """Evaluates resumes for enterprise ATS compatibility and recruiter readability."""

    STRONG_ACTION_VERBS = {
        'architected', 'engineered', 'implemented', 'developed', 'designed',
        'optimized', 'built', 'deployed', 'refactored', 'orchestrated',
        'automated', 'streamlined', 'scaled', 'benchmarked', 'integrated',
        'migrated', 'configured', 'containerized', 'profiled', 'debugged',
        'accelerated', 'reduced', 'delivered', 'spearheaded', 'formulated',
        'executed', 'constructed', 'modeled', 'secured', 'standardized',
        'analyzed', 'evaluated', 'resolved', 'validated', 'maintained'
    }

    WEAK_PASSIVE_PHRASES = [
        'worked on', 'helped with', 'responsible for', 'assisted with',
        'tried to', 'did some', 'looked into', 'handled tasks', 'duties included'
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
    def audit_resume(
        cls,
        resume_text: str,
        parsed_data: Optional[Dict[str, Any]] = None,
        target_role_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Performs a comprehensive ATS audit on resume text and optional role keyword requirements.
        Returns composite score (0-100), category breakdown, detected highlights, and actionable fixes.
        """
        text = resume_text or ""
        lower_text = text.lower()
        words = re.findall(r'\b[A-Za-z0-9_-]+\b', text)
        word_count = len(words)
        parsed_data = parsed_data or {}

        # 1. Contact & Social Presence (15%)
        contact_score, contact_findings, contact_issues = cls._evaluate_contact_info(text, lower_text, parsed_data)

        # 2. Section Architecture & Completeness (20%)
        section_score, section_findings, section_issues = cls._evaluate_section_architecture(lower_text)

        # 3. Action Verb Density (25%)
        verb_score, verbs_found, verb_issues = cls._evaluate_action_verbs(lower_text, words)

        # 4. Quantifiable Impact & Metrics (20%)
        metrics_score, metrics_found, metrics_issues = cls._evaluate_quantifiable_metrics(text)

        # 5. Formatting, Length & Role-Specific Keyword Density (20%)
        format_score, keywords_found, missing_target_keywords, format_issues = cls._evaluate_formatting_and_keywords(
            lower_text, word_count, target_role_skills
        )

        composite_score = round(
            (contact_score * 0.15) +
            (section_score * 0.20) +
            (verb_score * 0.25) +
            (metrics_score * 0.20) +
            (format_score * 0.20),
            1
        )
        composite_score = max(10.0, min(99.0, composite_score))

        if composite_score >= 85:
            tier_badge = "Excellent (Top 5% Candidate Pool)"
            tier_color = "success"
        elif composite_score >= 70:
            tier_badge = "Good (Shortlist Ready with Minor Tweaks)"
            tier_color = "primary"
        elif composite_score >= 50:
            tier_badge = "Moderate (Needs Optimization for Tier-1 Drives)"
            tier_color = "warning"
        else:
            tier_badge = "High Risk of ATS Rejection"
            tier_color = "danger"

        strengths = list(contact_findings) + list(section_findings)
        if verbs_found:
            strengths.append(f"Detected {len(verbs_found)} high-impact engineering action verbs.")
        if metrics_found:
            strengths.append(f"Included {len(metrics_found)} quantifiable impact metrics.")
        if keywords_found:
            strengths.append(f"Strong technical keyword footprint ({len(keywords_found)} core CSE terms matched).")

        actionable_improvements = contact_issues + section_issues + verb_issues + metrics_issues + format_issues

        return {
            'overall_score': composite_score,
            'tier_badge': tier_badge,
            'tier_color': tier_color,
            'word_count': word_count,
            'categories': {
                'contact_info': {'score': contact_score, 'label': 'Contact & Portfolio Links', 'weight': '15%'},
                'section_structure': {'score': section_score, 'label': 'Section Architecture', 'weight': '20%'},
                'action_verbs': {'score': verb_score, 'label': 'Action Verb Density', 'weight': '25%'},
                'quantifiable_impact': {'score': metrics_score, 'label': 'Quantifiable Metrics', 'weight': '20%'},
                'keyword_density': {'score': format_score, 'label': 'Keywords & Formatting', 'weight': '20%'}
            },
            'verbs_found': sorted(list(verbs_found))[:12],
            'metrics_found': metrics_found[:8],
            'keywords_found': sorted(list(keywords_found))[:16],
            'missing_target_keywords': missing_target_keywords[:8],
            'strengths': strengths,
            'improvements': actionable_improvements[:7]
        }

    @classmethod
    def _evaluate_contact_info(cls, text: str, lower_text: str, parsed_data: Dict[str, Any]) -> tuple:
        score = 0
        findings = []
        issues = []

        has_email = bool(re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)) or (
            parsed_data.get('email') not in (None, '', 'Not detected')
        )
        if has_email:
            score += 25
            findings.append("Valid professional email address detected.")
        else:
            issues.append("Add a clickable professional email address in your resume header.")

        has_phone = bool(re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3,5}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)) or (
            parsed_data.get('phone') not in (None, '', 'Not detected')
        )
        if has_phone:
            score += 25
            findings.append("Direct contact phone number verified.")
        else:
            issues.append("Add an active contact phone number cleanly formatted in the header.")

        has_github_url = bool(re.search(r'github\.com/[a-zA-Z0-9_-]+', lower_text))
        if has_github_url:
            score += 25
            findings.append("Direct GitHub profile URL detected.")
        elif 'github' in lower_text:
            score += 15
            findings.append("GitHub referenced; add direct profile URL (github.com/username).")
            issues.append("Include the full GitHub URL (github.com/username) instead of plain text.")
        else:
            issues.append("Add a GitHub profile URL showcasing repositories and commits.")

        has_linkedin = bool(re.search(r'linkedin\.com/in/[a-zA-Z0-9_-]+', lower_text))
        has_portfolio = bool(re.search(r'https?://[^\s]+(\.dev|\.me|\.io|vercel\.app|netlify\.app|onrender\.com)', lower_text))
        if has_linkedin or has_portfolio:
            score += 25
            findings.append("Professional LinkedIn / Live Portfolio URL detected.")
        else:
            issues.append("Include your LinkedIn profile URL (linkedin.com/in/your-handle) or portfolio website.")

        return score, findings, issues

    @classmethod
    def _evaluate_section_architecture(cls, lower_text: str) -> tuple:
        findings = []
        issues = []

        sections = {
            'education': ['education', 'academic', 'bachelor', 'b.tech', 'b.e', 'degree'],
            'skills': ['technical skills', 'skills', 'technologies', 'competencies', 'proficiencies'],
            'projects': ['projects', 'academic projects', 'personal projects', 'key projects'],
            'experience': ['experience', 'internship', 'work experience', 'employment'],
            'certifications': ['certifications', 'achievements', 'awards', 'publications']
        }

        detected = 0
        for sec, keywords in sections.items():
            if any(re.search(r'\b' + re.escape(k) + r'\b', lower_text) for k in keywords):
                detected += 1
            else:
                if sec == 'projects':
                    issues.append("Add a clear 'PROJECTS' heading with 2-3 engineering builds.")
                elif sec == 'experience':
                    issues.append("Include an 'EXPERIENCE / INTERNSHIPS' or Open-Source section.")
                elif sec == 'skills':
                    issues.append("Add a structured 'TECHNICAL SKILLS' section separating Languages, Frameworks & DBs.")

        score = int((detected / len(sections)) * 100)
        findings.append(f"ATS structure recognized {detected} of {len(sections)} standard sections.")
        return score, findings, issues

    @classmethod
    def _evaluate_action_verbs(cls, lower_text: str, words: List[str]) -> tuple:
        verbs_found = {w.lower() for w in words if w.lower() in cls.STRONG_ACTION_VERBS}
        issues = []
        count = len(verbs_found)

        if count >= 8:
            score = 100
        elif count >= 5:
            score = 82
        elif count >= 3:
            score = 62
        elif count >= 1:
            score = 42
        else:
            score = 20
            issues.append("Start project bullet points with strong verbs like 'Architected', 'Implemented', 'Optimized', or 'Engineered'.")

        passive_matches = [p for p in cls.WEAK_PASSIVE_PHRASES if re.search(r'\b' + re.escape(p) + r'\b', lower_text)]
        if passive_matches:
            score = max(10, score - 15)
            issues.append(f"Replace passive phrase '{passive_matches[0]}' with a decisive engineering verb like 'Spearheaded' or 'Designed'.")

        return score, verbs_found, issues

    @classmethod
    def _evaluate_quantifiable_metrics(cls, text: str) -> tuple:
        findings = []
        issues = []

        metric_patterns = [
            r'(\b\d+(?:\.\d+)?\s*%(?:\s+(?:increase|reduction|improvement|accuracy|decrease|growth|boost|faster|coverage))?)',
            r'(\b\d+(?:\.\d+)?\s*(?:ms|sec|seconds|minutes|hrs|hours)\b)',
            r'(\b\d+(?:\.\d+)?[kKmM]?\+?\s*(?:users|clients|requests|rps|qps|records|downloads|stars|queries)\b)',
            r'(\b(?:reduced|improved|accelerated|optimized|scaled|cut)\s+(?:latency\s+|runtime\s+)?by\s+\d+(?:\.\d+)?%?\b)',
            r'(\b\d+(?:\.\d+)?x\s*(?:faster|speedup|throughput)\b)'
        ]

        for pat in metric_patterns:
            for m in re.findall(pat, text, re.IGNORECASE):
                clean_m = m.strip()
                if clean_m not in findings and 2 <= len(clean_m) < 42:
                    findings.append(clean_m)

        count = len(findings)
        if count >= 4:
            score = 100
        elif count >= 2:
            score = 80
        elif count == 1:
            score = 55
            issues.append("Add more quantified outcomes (e.g., 'Reduced API latency by 42%', 'Handled 10k+ requests/min').")
        else:
            score = 30
            issues.append("Quantify your project achievements using percentages, response times (ms), or throughput numbers.")

        return score, findings, issues

    @classmethod
    def _evaluate_formatting_and_keywords(
        cls,
        lower_text: str,
        word_count: int,
        target_role_skills: Optional[List[str]] = None
    ) -> tuple:
        issues = []

        if 320 <= word_count <= 950:
            length_score = 100
        elif 220 <= word_count < 320:
            length_score = 75
            issues.append("Resume is slightly brief (under 320 words). Expand project implementations with tech architecture details.")
        elif word_count > 950:
            length_score = 80
            issues.append("Resume exceeds 950 words. Tighten bullets so recruiters can scan within 10 seconds on 1 page.")
        else:
            length_score = 40
            issues.append("Resume content is very brief (<220 words). Elaborate on projects, coursework, and technical tools.")

        keywords_found = set()
        for kw in cls.CORE_TECHNICAL_KEYWORDS:
            pat = r'(?<![A-Za-z0-9])' + re.escape(kw) + r'(?![A-Za-z0-9])'
            if re.search(pat, lower_text):
                keywords_found.add(kw)

        missing_target = []
        if target_role_skills:
            for r_sk in target_role_skills:
                sk_l = r_sk.lower().strip()
                tokens = [t for t in re.split(r'[\s&/,()]+', sk_l) if len(t) > 1]
                if sk_l in lower_text or any(re.search(r'\b' + re.escape(tok) + r'\b', lower_text) for tok in tokens[:2]):
                    keywords_found.add(r_sk)
                else:
                    missing_target.append(r_sk)

        kw_count = len(keywords_found)
        if kw_count >= 10:
            kw_score = 100
        elif kw_count >= 6:
            kw_score = 80
        elif kw_count >= 3:
            kw_score = 60
        else:
            kw_score = 35
            issues.append("Boost technical keyword density across languages, frameworks, DBMS, and DevOps tools.")

        if missing_target:
            issues.append(f"Consider integrating target role keywords if known: {', '.join(missing_target[:4])}.")

        final_score = int((length_score * 0.4) + (kw_score * 0.6))
        return final_score, keywords_found, missing_target, issues
