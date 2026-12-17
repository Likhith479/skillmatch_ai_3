"""
SkillMatch AI 3.0 — Verified-Only Resume Optimizer
Builds an ATS-structured resume strictly from verified credentials, live API telemetry,
and factual extracted resume entries. Unverified target skills and fabricated metrics
are strictly blocked until proven via assessment or live profile evidence.
"""

import re
from typing import Dict, Any, List, Optional
from app.ai.ats_scorer import ATSScorer


class VerifiedResumeOptimizer:
    """Enhances resume structure and evidence strictly from verified sources."""

    PASSIVE_VERB_REWRITES = [
        (r'\bworked\s+on\b', 'Implemented'),
        (r'\bhelped\s+with\b', 'Collaborated on'),
        (r'\bresponsible\s+for\b', 'Managed'),
        (r'\bassisted\s+with\b', 'Supported'),
        (r'\bdid\s+some\b', 'Executed'),
        (r'\blooked\s+into\b', 'Analyzed'),
        (r'\bhandled\s+tasks\b', 'Delivered tasks'),
        (r'\bduties\s+included\b', 'Executed deliverables covering'),
    ]

    @classmethod
    def _strengthen_factual_text(cls, text: str) -> str:
        """Upgrades passive phrasing to action verbs without altering numbers or facts."""
        cleaned = (text or "").strip()
        for pattern, replacement in cls.PASSIVE_VERB_REWRITES:
            cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE)
        return cleaned

    @classmethod
    def build_verified_resume(
        cls,
        raw_resume_text: str,
        parsed_data: Dict[str, Any],
        profile_meta: Optional[Dict[str, Any]] = None,
        validated_skills: Optional[List[Dict[str, Any]]] = None,
        target_role_title: str = "Software Developer",
        target_role_skills: Optional[List[str]] = None,
        github_stats: Optional[Dict[str, Any]] = None,
        leetcode_stats: Optional[Dict[str, Any]] = None,
        endorsements: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Generates a strictly verified optimized resume draft.
        Only adds skills/projects/credentials backed by passed assessments or LIVE_API telemetry.
        """
        profile_meta = profile_meta or {}
        validated_skills = validated_skills or []
        target_role_skills = target_role_skills or []
        github_stats = github_stats or {}
        leetcode_stats = leetcode_stats or {}
        endorsements = endorsements or []

        raw_text = (raw_resume_text or "").strip()
        edu = parsed_data.get('education') or {}

        cand_name = (profile_meta.get('full_name') or parsed_data.get('candidate_name') or 'Candidate').strip()
        email = profile_meta.get('email') or parsed_data.get('email')
        phone = profile_meta.get('phone') or parsed_data.get('phone')
        github_url = profile_meta.get('github_url') or (
            github_stats.get('profile_url') if github_stats.get('username') else None
        )
        leetcode_url = profile_meta.get('leetcode_url') or (
            leetcode_stats.get('profile_url') if leetcode_stats.get('username') else None
        )
        linkedin_url = profile_meta.get('linkedin_url')

        # Existing factual resume skills
        existing_skills = list(parsed_data.get('technical_skills') or [])
        existing_lower = {s.lower() for s in existing_skills}

        # Verified additions strictly from passed SkillMatch assessments + LIVE GitHub/LeetCode telemetry
        verified_additions: List[Dict[str, Any]] = []
        verified_lookup: Dict[str, Dict[str, Any]] = {}

        for vs in validated_skills:
            sk_name = vs.get('skill_name')
            if not sk_name:
                continue
            lvl = vs.get('proficiency_level', 3)
            cert_id = vs.get('cert_id')
            proof_str = f"Passed assessment (Level {lvl}/5" + (f", Cert {cert_id}" if cert_id else "") + ")"
            entry = {
                'skill_name': sk_name,
                'source_label': 'Verified Assessment',
                'proof': proof_str
            }
            verified_lookup[sk_name.lower()] = entry
            if sk_name.lower() not in existing_lower:
                existing_skills.append(sk_name)
                existing_lower.add(sk_name.lower())
            verified_additions.append(entry)

        if endorsements:
            for end in endorsements:
                sk_name = end.get('skill_name')
                if not sk_name:
                    continue
                entry = {
                    'skill_name': sk_name,
                    'source_label': end.get('badge', 'Live API Telemetry'),
                    'proof': end.get('evidence', 'Verified via live API profile sync')
                }
                if sk_name.lower() not in verified_lookup:
                    verified_lookup[sk_name.lower()] = entry
                    verified_additions.append(entry)
                if sk_name.lower() not in existing_lower:
                    existing_skills.append(sk_name)
                    existing_lower.add(sk_name.lower())

        # Any target-role skill neither in resume nor verified is strictly BLOCKED from injection
        unverified_blocked: List[Dict[str, str]] = []
        for req_sk in target_role_skills:
            req_l = req_sk.lower().strip()
            in_existing = any(req_l == ex or req_l in ex or ex in req_l for ex in existing_lower if len(ex) >= 2)
            in_verified = any(req_l == vk or req_l in vk or vk in req_l for vk in verified_lookup.keys())
            if not in_existing and not in_verified:
                unverified_blocked.append({
                    'skill_name': req_sk,
                    'reason': 'Blocked from auto-adding (unverified). Pass an assessment or sync verified evidence first.'
                })

        # Factual projects (existing resume projects + LIVE GitHub repos not already listed)
        clean_projects: List[Dict[str, str]] = []
        seen_titles = set()
        for proj in parsed_data.get('projects') or []:
            title = (proj.get('title') or '').strip()
            desc = cls._strengthen_factual_text(proj.get('description') or title)
            if title:
                seen_titles.add(title.lower())
                clean_projects.append({
                    'title': title,
                    'description': desc,
                    'source': 'Uploaded Resume (Verified Factual Rewrite)'
                })

        if github_stats.get('status_mode') == 'LIVE_API':
            for repo in (github_stats.get('top_repositories') or [])[:2]:
                r_name = (repo.get('name') or '').strip()
                if r_name and r_name.lower() not in seen_titles:
                    seen_titles.add(r_name.lower())
                    clean_projects.append({
                        'title': f"{r_name} ({repo.get('language', 'Code')})",
                        'description': f"Maintained public GitHub repository ({repo.get('stars', 0)} stars): {repo.get('desc', 'Public engineering repository.')}",
                        'source': 'Live GitHub API'
                    })

        # Verified Certifications & Evidence
        clean_certs: List[str] = list(parsed_data.get('certifications') or [])
        for vs in validated_skills:
            cert_id = vs.get('cert_id')
            sk_name = vs.get('skill_name')
            if cert_id and sk_name:
                cert_line = f"SkillMatch Verified {sk_name} (Level {vs.get('proficiency_level', 3)}/5) — ID: {cert_id}"
                if cert_line not in clean_certs:
                    clean_certs.append(cert_line)

        if leetcode_stats.get('status_mode') == 'LIVE_API' and leetcode_stats.get('total_solved', 0) > 0:
            clean_certs.append(
                f"Verified Problem Solving on LeetCode (@{leetcode_stats.get('username')}): "
                f"{leetcode_stats.get('total_solved')} accepted problems"
            )

        # Build clean ATS-friendly optimized resume document strictly from verified facts
        header_contacts = []
        if email and email != 'Not detected':
            header_contacts.append(email)
        if phone and phone != 'Not specified':
            header_contacts.append(phone)
        if github_url:
            header_contacts.append(github_url)
        if leetcode_url:
            header_contacts.append(leetcode_url)
        if linkedin_url:
            header_contacts.append(linkedin_url)

        lines = [cand_name.upper()]
        if header_contacts:
            lines.append(" | ".join(header_contacts))
        lines.append("")

        lines.append("TARGET ROLE SUMMARY")
        verified_count = len(verified_additions)
        lines.append(
            f"Computer Science candidate targeting {target_role_title} with "
            f"{len(existing_skills)} factual skills"
            + (f" ({verified_count} externally verified via assessments/APIs)." if verified_count else ".")
        )
        lines.append("")

        lines.append("EDUCATION")
        deg = profile_meta.get('degree') or edu.get('degree') or 'Computer Science & Engineering'
        inst = profile_meta.get('college') or edu.get('institution')
        if inst == 'Not detected':
            inst = None
        grad = profile_meta.get('graduation_year') or edu.get('graduation_year')
        cgpa_disp = edu.get('cgpa_display') or (str(profile_meta['cgpa']) if profile_meta.get('cgpa') is not None else None)
        edu_parts = [p for p in [deg, inst, str(grad) if grad else None, f"CGPA: {cgpa_disp}" if cgpa_disp else None] if p]
        lines.append(" | ".join(edu_parts))
        lines.append("")

        lines.append("TECHNICAL SKILLS")
        lines.append("Skills: " + (", ".join(sorted(set(existing_skills))) if existing_skills else "Pending verification"))
        if verified_additions:
            lines.append("Verified Credentials: " + "; ".join(f"{v['skill_name']} [{v['proof']}]" for v in verified_additions))
        lines.append("")

        if parsed_data.get('experience'):
            lines.append("EXPERIENCE & INTERNSHIPS")
            for exp in parsed_data['experience']:
                det = cls._strengthen_factual_text(exp.get('details') or exp.get('role') or '')
                if det:
                    lines.append(f"- {det}")
            lines.append("")

        if clean_projects:
            lines.append("PROJECTS & VERIFIED REPOSITORIES")
            for idx, cp in enumerate(clean_projects, start=1):
                lines.append(f"{idx}. {cp['title']}")
                lines.append(f"   - {cp['description']}")
            lines.append("")

        if clean_certs:
            lines.append("CERTIFICATIONS & VERIFIED EVIDENCE")
            for cert in clean_certs:
                lines.append(f"- {cert}")
            lines.append("")

        optimized_text = "\n".join(lines).strip()

        before_ats = ATSScorer.audit_resume(raw_text, parsed_data, target_role_skills=target_role_skills)
        after_ats = ATSScorer.audit_resume(
            optimized_text,
            {
                'email': email or 'Not detected',
                'phone': phone or 'Not specified',
                'education': edu,
                'technical_skills': existing_skills
            },
            target_role_skills=target_role_skills
        )

        return {
            'optimized_text': optimized_text,
            'verified_additions': verified_additions,
            'unverified_blocked': unverified_blocked,
            'verified_projects': clean_projects,
            'verified_certifications': clean_certs,
            'before_ats': before_ats,
            'after_ats': after_ats,
            'ats_delta': round(after_ats['overall_score'] - before_ats['overall_score'], 1),
            'target_role_title': target_role_title
        }
