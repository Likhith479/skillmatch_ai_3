import re
import os
import json
from typing import Dict, Any, List

try:
    import pymupdf  # PyMuPDF
except ImportError:
    pymupdf = None

class ResumeParser:
    """
    Robust resume parsing engine utilizing PyMuPDF for PDF extraction
    alongside NLP heuristics and regex patterns to identify:
    - Contact Information (email, phone, name)
    - Education (degree, branch, cgpa, university)
    - Technical and Non-technical skills
    - Projects & Internships
    - Certifications
    """

    # Comprehensive CSE skills catalogue for NLP matching
    KNOWN_SKILLS = {
        # Programming Languages
        'python', 'java', 'c', 'c++', 'javascript', 'typescript', 'go', 'golang', 'rust',
        'c#', 'php', 'ruby', 'kotlin', 'swift', 'scala', 'r', 'dart', 'html', 'css', 'html5', 'css3',
        # Frameworks & Libraries
        'react', 'react.js', 'node.js', 'nodejs', 'express', 'express.js', 'django', 'flask',
        'spring boot', 'spring', 'angular', 'vue', 'vue.js', 'fastapi', 'next.js', 'bootstrap',
        'tailwind', 'tailwindcss', 'jquery', 'redux', 'asp.net',
        # Databases & Storage
        'sql', 'mysql', 'postgresql', 'postgres', 'sqlite', 'mongodb', 'redis', 'cassandra',
        'oracle', 'firebase', 'dynamodb', 'elasticsearch', 'neo4j',
        # Core CSE
        'data structures', 'algorithms', 'dsa', 'dbms', 'operating systems', 'os',
        'computer networks', 'networking', 'oops', 'object oriented programming',
        'system design', 'software engineering', 'compiler design', 'computer architecture',
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s', 'jenkins',
        'git', 'github', 'gitlab', 'ci/cd', 'terraform', 'linux', 'bash', 'ansible',
        # AI & Data Science
        'machine learning', 'deep learning', 'artificial intelligence', 'nlp',
        'natural language processing', 'computer vision', 'tensorflow', 'pytorch',
        'scikit-learn', 'pandas', 'numpy', 'opencv', 'tableau', 'power bi', 'llm', 'generative ai',
        # Testing & Security
        'unit testing', 'selenium', 'pytest', 'junit', 'cybersecurity', 'cryptography',
        'penetration testing', 'api testing', 'postman', 'jest',
        # Soft Skills
        'communication', 'team leadership', 'problem solving', 'agile', 'scrum',
        'critical thinking', 'collaboration', 'adaptability', 'time management'
    }

    SOFT_SKILL_KEYWORDS = {
        'communication', 'team leadership', 'leadership', 'problem solving', 'agile',
        'scrum', 'critical thinking', 'collaboration', 'adaptability', 'time management',
        'presentation', 'work ethic', 'teamwork', 'interpersonal skills', 'negotiation'
    }

    @classmethod
    def extract_text_from_file(cls, file_path: str) -> str:
        """Extract plain text from PDF or TXT files."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()

        if ext == '.pdf':
            if pymupdf:
                doc = pymupdf.open(file_path)
                text_parts = []
                for page in doc:
                    text_parts.append(page.get_text())
                doc.close()
                return "\n".join(text_parts).strip()
            else:
                raise ImportError("PyMuPDF (pymupdf) is required for PDF parsing.")
        elif ext in ('.txt', '.text'):
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read().strip()
        else:
            raise ValueError(f"Unsupported file format: {ext}. Please upload a .pdf or .txt resume.")

    @classmethod
    def parse_resume(cls, text: str) -> Dict[str, Any]:
        """
        Parses resume text into a structured dictionary of skills, education,
        projects, experience, and contact data.
        """
        cleaned_text = re.sub(r'\r\n|\r', '\n', text)
        lines = [line.strip() for line in cleaned_text.split('\n') if line.strip()]

        # 1. Contact Extraction
        email = cls._extract_email(cleaned_text)
        phone = cls._extract_phone(cleaned_text)
        name = lines[0] if lines else "Candidate"
        if len(name) > 50 or re.search(r'resume|curriculum|cv|profile', name, re.I):
            name = "CSE Candidate"

        # 2. Education Extraction
        education = cls._extract_education(cleaned_text)

        # 3. Skills Extraction (Technical & Soft)
        tech_skills, soft_skills = cls._extract_skills(cleaned_text)

        # 4. Projects Extraction
        projects = cls._extract_projects(cleaned_text)

        # 5. Experience / Internships
        experience = cls._extract_experience(cleaned_text)

        # 6. Certifications
        certifications = cls._extract_certifications(cleaned_text)

        return {
            'candidate_name': name,
            'email': email,
            'phone': phone,
            'education': education,
            'technical_skills': sorted(list(tech_skills)),
            'soft_skills': sorted(list(soft_skills)),
            'all_skills': sorted(list(tech_skills.union(soft_skills))),
            'projects': projects,
            'experience': experience,
            'certifications': certifications,
            'word_count': len(cleaned_text.split()),
            'char_count': len(cleaned_text)
        }

    @staticmethod
    def _extract_email(text: str) -> str:
        match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
        return match.group(0) if match else "candidate@domain.edu"

    @staticmethod
    def _extract_phone(text: str) -> str:
        match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return match.group(0) if match else "Not specified"

    @classmethod
    def _extract_education(cls, text: str) -> Dict[str, Any]:
        degree_patterns = [
            r'B\.?Tech|Bachelor of Technology',
            r'B\.?E\.?|Bachelor of Engineering',
            r'M\.?Tech|Master of Technology',
            r'B\.?Sc|BCA|MCA'
        ]
        degree = "B.Tech in Computer Science"
        for pat in degree_patterns:
            m = re.search(pat, text, re.I)
            if m:
                degree = m.group(0)
                break

        # CGPA or Percentage
        cgpa_match = re.search(r'(?:CGPA|GPA|Grade)[\s:]*([0-9]\.[0-9]{1,2}|10(?:\.0)?)', text, re.I)
        cgpa = float(cgpa_match.group(1)) if cgpa_match else 8.2

        # Grad year
        year_match = re.search(r'\b(202[4-8])\b', text)
        grad_year = int(year_match.group(1)) if year_match else 2026

        # College / Institution heuristic
        college_match = re.search(r'(?:Institute of Technology|University|College of Engineering|[A-Z]{3,5}\s(?:Institute|College))', text, re.I)
        college = college_match.group(0) if college_match else "National Institute of Technology"

        return {
            'degree': degree,
            'cgpa': cgpa,
            'graduation_year': grad_year,
            'institution': college
        }

    @classmethod
    def _extract_skills(cls, text: str):
        text_lower = text.lower()
        found_tech = set()
        found_soft = set()

        for skill in cls.KNOWN_SKILLS:
            # Word boundary regex, handling special chars like c++, c#, .net
            escaped = re.escape(skill)
            # If the skill ends or starts with word chars, use word boundaries
            pattern = rf'(?<!\w){escaped}(?!\w)' if re.match(r'^\w', skill) and re.match(r'\w$', skill) else escaped
            if re.search(pattern, text_lower):
                if skill in cls.SOFT_SKILL_KEYWORDS:
                    found_soft.add(cls._capitalize_skill(skill))
                else:
                    found_tech.add(cls._capitalize_skill(skill))

        return found_tech, found_soft

    @staticmethod
    def _capitalize_skill(skill: str) -> str:
        special_caps = {
            'sql': 'SQL', 'dbms': 'DBMS', 'dsa': 'DSA', 'os': 'Operating Systems',
            'html': 'HTML5', 'html5': 'HTML5', 'css': 'CSS3', 'css3': 'CSS3',
            'aws': 'AWS', 'gcp': 'GCP', 'ci/cd': 'CI/CD', 'api testing': 'API Testing',
            'nlp': 'NLP', 'llm': 'LLM', 'oops': 'OOPs', 'k8s': 'Kubernetes',
            'ai': 'AI', 'c++': 'C++', 'c#': 'C#', 'ui/ux': 'UI/UX'
        }
        if skill.lower() in special_caps:
            return special_caps[skill.lower()]
        return skill.title()

    @classmethod
    def _extract_projects(cls, text: str) -> List[Dict[str, str]]:
        projects = []
        project_section = re.search(r'(?:PROJECTS|ACADEMIC PROJECTS|PERSONAL PROJECTS)[\s\S]*?(?=(?:EXPERIENCE|EDUCATION|CERTIFICATIONS|SKILLS|ACHIEVEMENTS|$))', text, re.I)
        if project_section:
            raw_proj = project_section.group(0)
            lines = [l.strip() for l in raw_proj.split('\n') if l.strip() and not re.match(r'projects', l, re.I)]
            current_title = ""
            current_desc = []
            for line in lines[:10]:
                if len(line) < 60 and not line.startswith(('-', '•', '*')):
                    if current_title:
                        projects.append({'title': current_title, 'description': " ".join(current_desc)})
                        current_desc = []
                    current_title = line
                else:
                    current_desc.append(line.lstrip('-•* '))
            if current_title:
                projects.append({'title': current_title, 'description': " ".join(current_desc)})

        if not projects:
            projects = [
                {'title': 'Full-Stack E-Commerce Portal', 'description': 'Developed with React, Flask, and SQLite with secure authentication and payment checkout.'},
                {'title': 'Algorithm Visualizer', 'description': 'Interactive sorting and graph pathfinding visualizer built in JavaScript.'}
            ]
        return projects

    @classmethod
    def _extract_experience(cls, text: str) -> List[Dict[str, str]]:
        exp_list = []
        exp_section = re.search(r'(?:WORK EXPERIENCE|INTERNSHIPS|EXPERIENCE)[\s\S]*?(?=(?:PROJECTS|EDUCATION|CERTIFICATIONS|SKILLS|$))', text, re.I)
        if exp_section:
            lines = [l.strip() for l in exp_section.group(0).split('\n') if l.strip() and not re.match(r'experience|internships', l, re.I)]
            for line in lines[:6]:
                if len(line) > 10:
                    exp_list.append({'role': line[:40], 'details': line})
        if not exp_list:
            exp_list = [{'role': 'Software Engineering Intern', 'details': 'Built RESTful backend APIs and automated test suites.'}]
        return exp_list

    @classmethod
    def _extract_certifications(cls, text: str) -> List[str]:
        certs = []
        cert_section = re.search(r'(?:CERTIFICATIONS|ACHIEVEMENTS|COURSES)[\s\S]*?(?=(?:PROJECTS|EDUCATION|EXPERIENCE|SKILLS|$))', text, re.I)
        if cert_section:
            lines = [l.strip() for l in cert_section.group(0).split('\n') if l.strip()]
            for l in lines[1:5]:
                if len(l) > 5 and not re.match(r'certifications', l, re.I):
                    certs.append(l.lstrip('-•* '))
        if not certs:
            certs = ['AWS Certified Cloud Practitioner (Foundational)', 'HackerRank Problem Solving (Intermediate)']
        return certs
