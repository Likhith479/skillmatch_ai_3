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
        'tailwind', 'tailwindcss', 'jquery', 'redux', 'asp.net', 'vite', 'rest api', 'rest apis',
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
    def _extract_pdf_doc_content(cls, doc) -> str:
        """Extracts visible PDF text plus embedded hyperlink URIs (GitHub, LeetCode, LinkedIn, Email)."""
        text_parts = []
        hyperlink_uris = []
        for page in doc:
            text_parts.append(page.get_text("text"))
            try:
                for lnk in page.get_links() or []:
                    uri = (lnk.get("uri") or "").strip()
                    if uri and uri.lower().startswith(("http://", "https://", "mailto:")) and uri not in hyperlink_uris:
                        hyperlink_uris.append(uri)
            except Exception:
                pass
        raw = "\n".join(text_parts)
        normalized = cls._normalize_pdf_text(raw).strip()
        lower_norm = normalized.lower()
        missing_uris = []
        for uri in hyperlink_uris:
            clean_uri = uri[7:] if uri.lower().startswith("mailto:") else uri
            if clean_uri.lower() not in lower_norm:
                missing_uris.append(clean_uri)
        if missing_uris:
            normalized = f"{normalized}\nLinked Profiles: {' | '.join(missing_uris)}"
        return normalized

    @classmethod
    def extract_text_from_pdf_bytes(cls, pdf_bytes: bytes) -> str:
        """Extract plain text and hyperlink URIs from an in-memory PDF stream."""
        if not pymupdf:
            raise ImportError("PyMuPDF (pymupdf) is required for PDF parsing.")
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        try:
            return cls._extract_pdf_doc_content(doc)
        finally:
            doc.close()

    @classmethod
    def extract_text_from_file(cls, file_path: str) -> str:
        """Extract plain text (and PDF hyperlink URIs) from PDF or TXT files."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()

        if ext == '.pdf':
            if pymupdf:
                doc = pymupdf.open(file_path)
                try:
                    return cls._extract_pdf_doc_content(doc)
                finally:
                    doc.close()
            else:
                raise ImportError("PyMuPDF (pymupdf) is required for PDF parsing.")
        elif ext in ('.txt', '.text'):
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return cls._normalize_pdf_text(f.read()).strip()
        else:
            raise ValueError(f"Unsupported file format: {ext}. Please upload a .pdf or .txt resume.")

    @staticmethod
    def _normalize_pdf_text(text: str) -> str:
        """Normalizes weird PDF whitespace, zero-width chars, and dashes while preserving newlines."""
        if not text:
            return ""
        text = text.replace('\xa0', ' ').replace('\u200b', '').replace('\ufeff', '')
        text = text.replace('\u2013', '-').replace('\u2014', '-').replace('\u2212', '-')
        text = re.sub(r'\r\n|\r', '\n', text)
        lines = [re.sub(r'[ \t]{2,}', ' ', ln).strip() for ln in text.split('\n')]
        return "\n".join(lines)

    @classmethod
    def parse_resume(cls, text: str) -> Dict[str, Any]:
        """
        Parses resume text into a structured dictionary of skills, education,
        projects, experience, and contact data without fabricating missing fields.
        """
        cleaned_text = cls._normalize_pdf_text(text or "")
        lines = [line.strip() for line in cleaned_text.split('\n') if line.strip()]

        # 1. Contact Extraction
        email = cls._extract_email(cleaned_text)
        phone = cls._extract_phone(cleaned_text)
        name = cls._extract_name(lines)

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

    @classmethod
    def validate_resume_document(cls, text: str, parsed_data: Dict[str, Any] = None) -> tuple:
        """
        Verifies whether uploaded text is genuinely a resume/CV rather than an unrelated
        sheet, timetable, invoice, or random notes. Returns (is_valid, signals_count, reason).
        """
        cleaned = (text or "").strip()
        words = cleaned.split()
        if len(words) < 20:
            return False, 0, "Document has too few words (< 20) to be a valid resume."

        parsed = parsed_data or cls.parse_resume(cleaned)
        lower_text = cleaned.lower()

        signals = 0
        if parsed.get('email') not in (None, '', 'Not detected') or parsed.get('phone') not in (None, '', 'Not specified'):
            signals += 1
        edu = parsed.get('education') or {}
        if edu.get('degree') not in (None, '', 'Not specified') or edu.get('cgpa') is not None:
            signals += 1
        if len(parsed.get('all_skills') or []) >= 2:
            signals += 1
        if parsed.get('projects') or parsed.get('experience') or parsed.get('certifications'):
            signals += 1
        section_hits = sum(
            1 for kw in ('education', 'skills', 'projects', 'experience', 'internship', 'summary', 'objective', 'curriculum vitae', 'resume')
            if re.search(rf'\b{re.escape(kw)}\b', lower_text)
        )
        if section_hits >= 2:
            signals += 1

        if signals < 2:
            return (
                False,
                signals,
                "The uploaded file does not appear to be a valid resume (missing resume sections, education, skills, or contact details)."
            )
        return True, signals, "Valid resume document detected."

    @staticmethod
    def _extract_name(lines: List[str]) -> str:
        for line in lines[:5]:
            if re.search(r'^(resume|curriculum\s*vitae|cv|profile|summary|contact)\b', line, re.I):
                continue
            # Strip pipe/bullet contact info if combined on line 1 (e.g. "Alex Kumar | alex@test.dev")
            candidate = re.split(r'\s*[|•]\s*|\s+(?=https?://)|(?=\S+@\S+)', line)[0].strip(' -|:,•')
            if candidate and 2 <= len(candidate) <= 50 and not re.search(r'\d{5,}|@', candidate):
                return candidate
        return "Candidate"

    @staticmethod
    def _extract_email(text: str) -> str:
        match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
        return match.group(0) if match else "Not detected"

    @staticmethod
    def _extract_phone(text: str) -> str:
        match = re.search(r'(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\d{5}[-.\s]?\d{5})', text)
        return match.group(0).strip() if match else "Not specified"

    @classmethod
    def _extract_cgpa(cls, text: str):
        """
        Extracts degree CGPA/GPA cleanly across real resume formats without falling back to a fake number.
        Returns (numeric_cgpa, display_label) where numeric_cgpa is float 0..10 (or None) and display_label
        preserves qualifiers like '9+ / 10'.
        """
        cgpa_patterns = [
            # Label + optional parenthetical note + separator + value (supports 9+, 9.25, 10/10, multiline)
            r'\b(?:C\.?G\.?P\.?A\.?|S\.?G\.?P\.?A\.?|G\.?P\.?A\.?|Cumulative\s+GPA|Grade\s+Point(?:\s+Average)?)(?:\s*\([^)]{1,35}\))?(?:\s+(?:of|is))?[\s:=\-|]*?(10(?:\.0{1,2})?|[0-9](?:\.[0-9]{1,2})?)\s*(\+?)(?:\s*/\s*(?:10(?:\.0+)?|4(?:\.0+)?))?(?!\.\d)(?!\d)',
            # Explicit 'Grade: 9.25' (decimal required so 'Grade 10' high-school label never falsely matches)
            r'\bGrade\s*[:\-]\s*(10\.0{1,2}|[0-9]\.[0-9]{1,2})\s*(\+?)(?:\s*/\s*10(?:\.0+)?)?(?!\.\d)(?!\d)',
            # Value immediately followed by optional '+' and /10 or 'out of 10'
            r'(?<![\d.])(10(?:\.0{1,2})?|[4-9](?:\.[0-9]{1,2})?)\s*(\+?)\s*(?:/\s*10(?:\.0+)?|out\s+of\s+10(?:\.0+)?)\b(?!\.\d)',
            # Value immediately followed by optional '+' and CGPA/GPA/SGPA (e.g. "9.35 CGPA" or "9+ CGPA")
            r'(?<![\d.])(10(?:\.0{1,2})?|[0-9](?:\.[0-9]{1,2})?)\s*(\+?)\s*(?:C\.?G\.?P\.?A\.?|S\.?G\.?P\.?A\.?|G\.?P\.?A\.?)\b',
        ]
        school_marker = re.compile(r'\b(?:class\s*(?:x|10|xii|12)|10th|12th|sslc|hsc|matric|secondary\s+school|high\s+school|cbse|icse)\b', re.I)
        college_marker = re.compile(r'\b(?:b\.?\s*tech|b\.e\.?|m\.?\s*tech|bachelor|master|engineering|university|institute|college|semester|sem)\b', re.I)

        candidates = []
        for pat in cgpa_patterns:
            for m in re.finditer(pat, text, re.I):
                try:
                    val = float(m.group(1))
                    if not (0.0 < val <= 10.0):
                        continue
                    plus = m.group(2) if m.lastindex and m.lastindex >= 2 else ''
                    ctx_start = max(0, m.start() - 80)
                    ctx_end = min(len(text), m.end() + 40)
                    ctx = text[ctx_start:ctx_end]
                    line_ctx = text[text.rfind('\n', 0, m.start()) + 1 : (text.find('\n', m.end()) if text.find('\n', m.end()) != -1 else len(text))]

                    priority = 1
                    if college_marker.search(ctx):
                        priority = 2
                    if school_marker.search(line_ctx) and not college_marker.search(line_ctx):
                        priority = 0
                    num_val = round(val, 2)
                    disp = f"{m.group(1)}{plus}"
                    candidates.append((priority, m.start(), num_val, disp))
                except (ValueError, TypeError):
                    continue

        if candidates:
            candidates.sort(key=lambda item: (-item[0], item[1]))
            return candidates[0][2], candidates[0][3]

        # Proximity fallback for detached PDF table columns when 'CGPA'/'GPA' header appears nearby
        for lbl in re.finditer(r'\b(?:C\.?G\.?P\.?A\.?|S\.?G\.?P\.?A\.?|G\.?P\.?A\.?)\b', text, re.I):
            window = text[max(0, lbl.start() - 40):min(len(text), lbl.end() + 160)]
            for num_m in re.finditer(r'(?<![\d.])(10\.0{1,2}|[5-9](?:\.[0-9]{1,2})?)(\+?)(?!\.\d)(?!\d)', window):
                try:
                    val = float(num_m.group(1))
                    if 5.0 <= val <= 10.0:
                        return round(val, 2), f"{num_m.group(1)}{num_m.group(2)}"
                except (ValueError, TypeError):
                    continue

        return None, None

    @classmethod
    def _extract_education(cls, text: str) -> Dict[str, Any]:
        degree_patterns = [
            r'\bB\.?\s*Tech(?:\s+in\s+[A-Za-z &]+)?|\bBachelor\s+of\s+Technology(?:\s+in\s+[A-Za-z &]+)?',
            r'\bB\.E\.?(?:\s+in\s+[A-Za-z &]+)?|\bBachelor\s+of\s+Engineering(?:\s+in\s+[A-Za-z &]+)?',
            r'\bM\.?\s*Tech(?:\s+in\s+[A-Za-z &]+)?|\bMaster\s+of\s+Technology(?:\s+in\s+[A-Za-z &]+)?',
            r'\bB\.?\s*Sc\.?(?:\s+in\s+[A-Za-z &]+)?|\bM\.?\s*Sc\.?(?:\s+in\s+[A-Za-z &]+)?|\bB\.?C\.?A\.?\b|\bM\.?C\.?A\.?\b',
        ]
        degree = "Not detected"
        for idx, pat in enumerate(degree_patterns):
            # Case-sensitive only for bare "BE" avoidance; allow case-insensitive except bare short tokens
            flags = 0 if idx == 1 and not re.search(r'Bachelor', pat) else re.I
            if idx == 1:
                # Strict check for B.E. / B.E / Bachelor of Engineering so 'backend' or 'between' never matches
                m = re.search(r'(?<![A-Za-z])(?:B\.E\.?|Bachelor\s+of\s+Engineering)(?:\s+in\s+[A-Za-z &]+)?\b', text)
                if not m:
                    m = re.search(r'\bBachelor\s+of\s+Engineering(?:\s+in\s+[A-Za-z &]+)?\b', text, re.I)
            else:
                m = re.search(pat, text, re.I)
            if m:
                degree = m.group(0).strip().split('\n')[0][:65]
                break

        cgpa, cgpa_display = cls._extract_cgpa(text)

        # Graduation year: prefer end year of academic range or graduation context over arbitrary years
        grad_year = None
        grad_ctx = re.search(
            r'(?:Expected\s*Graduation|Graduation|Graduating|Batch|Class\s+of|20[12][0-9]\s*[-to]+\s*)(20[23][0-9])\b',
            text, re.I
        )
        if grad_ctx:
            grad_year = int(grad_ctx.group(1))
        else:
            range_m = re.search(r'\b20[12][0-9]\s*[-/]\s*(20[23][0-9])\b', text)
            if range_m:
                grad_year = int(range_m.group(1))
            else:
                year_m = re.search(r'\b(202[2-9]|203[0-2])\b', text)
                if year_m:
                    grad_year = int(year_m.group(1))

        # College / Institution extraction
        college = "Not detected"
        for line in text.split('\n'):
            clean_ln = line.strip()
            if len(clean_ln) > 120:
                continue
            if re.search(r'\b(?:Institute\s+of\s+Technology|University|College\s+of\s+Engineering|School\s+of\s+Engineering|IIT\s+\w+|NIT\s+\w+|IIIT\s+\w+|BITS\s+\w+|VIT\b|SRM\b|RVCE\b|PES\b|BMS\b|MIT\b)', clean_ln, re.I):
                inst_part = re.split(r'\s*\|\s*|\bCGPA\b|\bGPA\b|\b20\d{2}\b', clean_ln, flags=re.I)[0].strip(' ,|-')
                if len(inst_part) >= 4:
                    college = inst_part[:90]
                    break

        return {
            'degree': degree,
            'cgpa': cgpa,
            'cgpa_display': cgpa_display,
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
            'rest api': 'REST API', 'rest apis': 'REST API',
            'nlp': 'NLP', 'llm': 'LLM', 'oops': 'OOPs', 'k8s': 'Kubernetes',
            'ai': 'AI', 'c++': 'C++', 'c#': 'C#', 'ui/ux': 'UI/UX',
            'react': 'React.js', 'react.js': 'React.js',
            'node.js': 'Node.js', 'nodejs': 'Node.js',
            'next.js': 'Next.js', 'express.js': 'Express.js', 'vue.js': 'Vue.js',
            'postgres': 'PostgreSQL', 'postgresql': 'PostgreSQL',
            'javascript': 'JavaScript', 'typescript': 'TypeScript',
            'github': 'GitHub', 'scikit-learn': 'Scikit-Learn', 'power bi': 'Power BI'
        }
        if skill.lower() in special_caps:
            return special_caps[skill.lower()]
        return skill.title()

    @staticmethod
    def _is_placeholder(line: str) -> bool:
        """Detects unfilled template bracket text such as '[Add certifications, if any]'."""
        cleaned = line.strip()
        return bool(re.match(r'^\[.*\]$', cleaned) or re.search(r'\[add\s+[^\]]+\]', cleaned, re.I))

    @staticmethod
    def _extract_section_lines(text: str, start_header_regex: str) -> List[str]:
        """
        Extracts content lines inside a named resume section until the next recognized
        section heading on its own line (avoiding mid-sentence truncation).
        """
        stop_headers = (
            r'TECHNICAL\s+SKILLS|CORE\s+SKILLS|SKILLS|PROJECTS|ACADEMIC\s+PROJECTS|PERSONAL\s+PROJECTS|'
            r'WORK\s+EXPERIENCE|INTERNSHIPS?|EXPERIENCE|EDUCATION|ACADEMIC\s+DETAILS|'
            r'ACADEMIC\s*/?\s*RESEARCH\s+INTERESTS|RESEARCH\s+INTERESTS|OTHER\s+INTERESTS|'
            r'EXTRACURRICULAR(?:\s*/\s*ACTIVITIES)?|ACTIVITIES|LANGUAGES|HOBBIES|'
            r'CERTIFICATIONS?|ACHIEVEMENTS?|COURSES|PUBLICATIONS|SUMMARY|OBJECTIVE|DECLARATION'
        )
        pattern = rf'(?:^|\n)\s*(?:{start_header_regex})\s*[:\-]?\s*(.*?)(?=\n\s*(?:{stop_headers})\s*(?:[:\-]|\n|$)|\Z)'
        match = re.search(pattern, text, re.I | re.S)
        if not match:
            return []
        raw_body = match.group(1) or ""
        return [ln.strip() for ln in raw_body.split('\n') if ln.strip() and not ResumeParser._is_placeholder(ln)]

    @classmethod
    def _extract_projects(cls, text: str) -> List[Dict[str, str]]:
        lines = cls._extract_section_lines(text, r'(?:ACADEMIC\s+|PERSONAL\s+)?PROJECTS?')
        projects: List[Dict[str, str]] = []
        current_title = ""
        current_desc: List[str] = []

        for line in lines[:24]:
            is_bullet = line.startswith(('-', '•', '*'))
            is_numbered_heading = bool(re.match(r'^\d+[.)]\s+', line)) and len(line) <= 110
            looks_like_new_heading = (
                not is_bullet
                and len(line) <= 110
                and not line.endswith('.')
                and bool(re.match(r'^[A-Z0-9]', line))
            )
            if is_numbered_heading or (looks_like_new_heading and (not current_title or current_desc)):
                if current_title:
                    projects.append({'title': current_title, 'description': " ".join(current_desc) or current_title})
                    current_desc = []
                current_title = re.sub(r'^\d+[.)]\s*', '', line).strip(' :-')
            else:
                cleaned_line = line.lstrip('-•* ').strip()
                if cls._is_placeholder(cleaned_line):
                    continue
                if not current_title:
                    title_part = cleaned_line.split(':', 1)[0][:60] if ':' in cleaned_line else cleaned_line[:55]
                    projects.append({'title': title_part.strip(), 'description': cleaned_line})
                else:
                    current_desc.append(cleaned_line)

        if current_title:
            projects.append({'title': current_title, 'description': " ".join(current_desc) or current_title})
        return projects

    @classmethod
    def _extract_experience(cls, text: str) -> List[Dict[str, str]]:
        lines = cls._extract_section_lines(text, r'WORK\s+EXPERIENCE(?:\s*(?:&|AND)\s*INTERNSHIPS?)?|INTERNSHIPS?|EXPERIENCE')
        exp_list: List[Dict[str, str]] = []
        for line in lines[:8]:
            cleaned = line.lstrip('-•* ').strip()
            if len(cleaned) > 4 and not cls._is_placeholder(cleaned):
                role_label = cleaned.split('|', 1)[0].split(':', 1)[0].strip()[:55]
                exp_list.append({'role': role_label or cleaned[:40], 'details': cleaned})
        return exp_list

    @classmethod
    def _extract_certifications(cls, text: str) -> List[str]:
        lines = cls._extract_section_lines(text, r'CERTIFICATIONS?|ACHIEVEMENTS?|COURSES')
        certs: List[str] = []
        for line in lines[:8]:
            cleaned = line.lstrip('-•* ').strip()
            if len(cleaned) > 3 and not cls._is_placeholder(cleaned):
                certs.append(cleaned)
        return certs
