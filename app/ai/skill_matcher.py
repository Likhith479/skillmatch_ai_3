import re
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SkillMatcher:
    """
    Explainable AI Skill Matcher combining TF-IDF Vectorization,
    Cosine Similarity, and Multi-Tier Weighted Skill & Proficiency Alignment.
    """

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=1500
        )

    def compute_match(
        self,
        candidate_text: str,
        student_skills_map: Dict[str, Dict[str, Any]], # {skill_name: {'self_rating': int, 'validated_rating': int, 'is_validated': bool}}
        role_title: str,
        role_description: str,
        role_skills_list: List[Dict[str, Any]] # [{'name': str, 'importance': str, 'required_proficiency': int, 'weight': float}]
    ) -> Dict[str, Any]:
        """
        Computes an explainable skill match score between candidate profile and a target job role.
        """
        # 1. TF-IDF & Cosine Similarity on Full Textual Representation
        # Build composite profile text
        skills_text = " ".join([f"{name} " * max(1, meta.get('validated_rating', meta.get('self_rating', 1))) for name, meta in student_skills_map.items()])
        full_candidate_text = f"{candidate_text} {skills_text}"
        
        role_skills_text = " ".join([f"{rs['name']} " * int(rs['weight'] * 2) for rs in role_skills_list])
        full_role_text = f"{role_title} {role_description} {role_skills_text}"

        tfidf_sim = 0.0
        try:
            if not (full_candidate_text.strip() and full_role_text.strip()):
                tfidf_sim = 0.0
            else:
                tfidf_matrix = self.vectorizer.fit_transform([full_candidate_text, full_role_text])
                sim_matrix = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
                tfidf_sim = float(sim_matrix[0][0])
        except Exception:
            tfidf_sim = 0.0

        # 2. Weighted Role Skill Alignment
        total_weight = 0.0
        matched_weight = 0.0
        proficiency_sum = 0.0

        matched_skills = []
        partial_skills = []
        missing_skills = []

        # Normalize skill keys for comparison
        candidate_norm = {k.lower().strip(): (k, v) for k, v in student_skills_map.items()}

        for rs in role_skills_list:
            rs_name = rs['name']
            rs_norm = rs_name.lower().strip()
            importance = rs.get('importance', 'core')
            req_prof = rs.get('required_proficiency', 3)
            weight = rs.get('weight', 1.5 if importance == 'core' else (2.0 if importance == 'critical' else 1.0))
            
            total_weight += weight

            if rs_norm in candidate_norm:
                orig_name, student_meta = candidate_norm[rs_norm]
                curr_prof = student_meta.get('validated_rating') or student_meta.get('self_rating', 1)
                is_val = student_meta.get('is_validated', False)

                # Proficiency ratio
                prof_ratio = min(1.0, curr_prof / req_prof)
                proficiency_sum += prof_ratio * weight

                if curr_prof >= req_prof:
                    matched_weight += weight
                    matched_skills.append({
                        'name': rs_name,
                        'importance': importance,
                        'required_proficiency': req_prof,
                        'current_proficiency': curr_prof,
                        'is_validated': is_val,
                        'status': 'Fully Qualified',
                        'gap': 0
                    })
                else:
                    # Partial match
                    matched_weight += weight * 0.7
                    partial_skills.append({
                        'name': rs_name,
                        'importance': importance,
                        'required_proficiency': req_prof,
                        'current_proficiency': curr_prof,
                        'is_validated': is_val,
                        'status': 'Proficiency Gap',
                        'gap': req_prof - curr_prof
                    })
            else:
                missing_skills.append({
                    'name': rs_name,
                    'importance': importance,
                    'required_proficiency': req_prof,
                    'current_proficiency': 0,
                    'is_validated': False,
                    'status': 'Missing Skill',
                    'gap': req_prof
                })

        # Calculations
        skill_coverage_ratio = (len(matched_skills) + 0.6 * len(partial_skills)) / max(1, len(role_skills_list))
        weighted_skill_ratio = (matched_weight / total_weight) if total_weight > 0 else 0.0
        proficiency_alignment_ratio = (proficiency_sum / total_weight) if total_weight > 0 else 0.0

        # Composite Formula:
        # 30% TF-IDF Cosine Similarity + 45% Weighted Skill Overlap + 25% Proficiency Alignment
        composite_score = (
            (0.30 * tfidf_sim) +
            (0.45 * weighted_skill_ratio) +
            (0.25 * proficiency_alignment_ratio)
        ) * 100.0

        composite_score = max(5.0, min(98.5, round(composite_score, 1)))

        # Explainable Justification Breakdown
        explanation = self._generate_explanation(
            composite_score=composite_score,
            role_title=role_title,
            matched_count=len(matched_skills),
            partial_count=len(partial_skills),
            missing_count=len(missing_skills),
            missing_skills=missing_skills,
            critical_missing=[s['name'] for s in missing_skills if s['importance'] == 'critical']
        )

        return {
            'role_title': role_title,
            'match_score': composite_score,
            'tfidf_similarity': round(tfidf_sim * 100, 1),
            'skill_coverage_percentage': round(skill_coverage_ratio * 100, 1),
            'proficiency_alignment': round(proficiency_alignment_ratio * 100, 1),
            'matched_skills': matched_skills,
            'partial_skills': partial_skills,
            'missing_skills': missing_skills,
            'total_role_skills': len(role_skills_list),
            'matched_count': len(matched_skills),
            'partial_count': len(partial_skills),
            'missing_count': len(missing_skills),
            'explanation': explanation
        }

    @staticmethod
    def _generate_explanation(
        composite_score: float,
        role_title: str,
        matched_count: int,
        partial_count: int,
        missing_count: int,
        missing_skills: List[Dict[str, Any]],
        critical_missing: List[str]
    ) -> str:
        if composite_score >= 80.0:
            readiness = f"High Placement Readiness for {role_title}. You meet the primary technical prerequisites."
        elif composite_score >= 60.0:
            readiness = f"Moderate Placement Readiness for {role_title}. You possess core foundational competencies but have specific skill gaps."
        else:
            readiness = f"Early Preparation Stage for {role_title}. Substantial foundational coursework and hands-on projects are required."

        parts = [readiness]
        parts.append(f"Out of required requirements, you meet {matched_count} skills at target proficiency, have {partial_count} partial skills requiring upgrade, and {missing_count} missing skills.")

        if critical_missing:
            parts.append(f"High Priority Alert: Critical role skills missing: {', '.join(critical_missing[:4])}. Focus your learning roadmap on these first.")
        elif missing_skills:
            top_miss = [m['name'] for m in missing_skills[:3]]
            parts.append(f"Next recommended skills to acquire: {', '.join(top_miss)}.")

        return " ".join(parts)
