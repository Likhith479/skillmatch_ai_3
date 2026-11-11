from typing import List, Dict, Any
from app.ai.skill_matcher import SkillMatcher

class CareerReadinessSimulator:
    """
    "What If I Learn This Skill?" Career Readiness Simulator.
    Simulates the prospective impact of acquiring or upgrading specific skills
    on career match scores, company eligibility, and competitive readiness.
    """

    def __init__(self):
        self.matcher = SkillMatcher()

    def simulate_upgrade(
        self,
        current_candidate_text: str,
        current_skills_map: Dict[str, Dict[str, Any]],
        role_title: str,
        role_description: str,
        role_skills_list: List[Dict[str, Any]],
        simulated_upgrades: Dict[str, int] # {skill_name: simulated_proficiency_level (1-5)}
    ) -> Dict[str, Any]:
        """
        Runs a dual matching pass:
        1. Baseline score using current validated/self ratings
        2. Simulated score incorporating hypothesized skill acquisitions/upgrades
        Returns the before-and-after comparison with explainable lift analytics.
        """
        # Baseline Match
        baseline_result = self.matcher.compute_match(
            candidate_text=current_candidate_text,
            student_skills_map=current_skills_map,
            role_title=role_title,
            role_description=role_description,
            role_skills_list=role_skills_list
        )

        # Clone and inject simulated upgrades
        simulated_skills_map = {k: dict(v) for k, v in current_skills_map.items()}
        for s_name, target_level in simulated_upgrades.items():
            norm_key = s_name.strip()
            # If already present, simulate upgrade
            found = False
            for existing_k in list(simulated_skills_map.keys()):
                if existing_k.lower() == norm_key.lower():
                    simulated_skills_map[existing_k]['validated_rating'] = target_level
                    simulated_skills_map[existing_k]['self_rating'] = target_level
                    found = True
                    break
            if not found:
                simulated_skills_map[norm_key] = {
                    'self_rating': target_level,
                    'validated_rating': target_level,
                    'is_validated': False,
                    'source': 'simulated'
                }

        # Simulated Match
        simulated_result = self.matcher.compute_match(
            candidate_text=f"{current_candidate_text} " + " ".join([f"{k} " * v for k, v in simulated_upgrades.items()]),
            student_skills_map=simulated_skills_map,
            role_title=role_title,
            role_description=role_description,
            role_skills_list=role_skills_list
        )

        score_delta = round(simulated_result['match_score'] - baseline_result['match_score'], 1)
        coverage_delta = round(simulated_result['skill_coverage_percentage'] - baseline_result['skill_coverage_percentage'], 1)

        return {
            'role_title': role_title,
            'baseline_score': baseline_result['match_score'],
            'simulated_score': simulated_result['match_score'],
            'score_lift': score_delta,
            'baseline_coverage': baseline_result['skill_coverage_percentage'],
            'simulated_coverage': simulated_result['skill_coverage_percentage'],
            'coverage_lift': coverage_delta,
            'baseline_missing_count': baseline_result['missing_count'],
            'simulated_missing_count': simulated_result['missing_count'],
            'skills_upgraded': simulated_upgrades,
            'is_simulation': True,
            'disclaimer': 'Simulated Projection only. This demonstrates hypothetical career readiness impact and does not alter your validated credentials until assessments are completed.'
        }
