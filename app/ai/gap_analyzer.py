from typing import List, Dict, Any

class SkillGapAnalyzer:
    """
    Detailed Skill Gap Analyzer that compares student competencies against
    target job roles or specific company requirements, assigning priorities
    (High, Medium, Low) and estimating learning effort.
    """

    @classmethod
    def analyze_gaps(
        cls,
        matched_breakdown: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Takes the output of SkillMatcher and generates prioritized gap items
        with actionable next steps and estimated completion hours.
        """
        gap_items = []

        # Process Missing Skills
        for item in matched_breakdown.get('missing_skills', []):
            importance = item.get('importance', 'core')
            req_prof = item.get('required_proficiency', 3)

            if importance == 'critical':
                priority = 'High'
                est_hours = 25.0 * (req_prof / 3.0)
            elif importance == 'core':
                priority = 'Medium' if req_prof <= 2 else 'High'
                est_hours = 18.0 * (req_prof / 3.0)
            else: # preferred
                priority = 'Low'
                est_hours = 10.0 * (req_prof / 3.0)

            gap_items.append({
                'skill_name': item['name'],
                'gap_type': 'Missing Skill',
                'priority': priority,
                'current_proficiency': 0,
                'target_proficiency': req_prof,
                'proficiency_gap': req_prof,
                'estimated_hours': round(est_hours, 1),
                'action_recommendation': f"Start foundational tutorials and build mini-projects to reach Level {req_prof}."
            })

        # Process Partial Skills (Proficiency Deficit)
        for item in matched_breakdown.get('partial_skills', []):
            importance = item.get('importance', 'core')
            req_prof = item.get('required_proficiency', 3)
            curr_prof = item.get('current_proficiency', 1)
            diff = req_prof - curr_prof

            if importance == 'critical' or diff >= 2:
                priority = 'High'
            elif importance == 'core':
                priority = 'Medium'
            else:
                priority = 'Low'

            est_hours = 8.0 * diff

            gap_items.append({
                'skill_name': item['name'],
                'gap_type': 'Proficiency Gap',
                'priority': priority,
                'current_proficiency': curr_prof,
                'target_proficiency': req_prof,
                'proficiency_gap': diff,
                'estimated_hours': round(est_hours, 1),
                'action_recommendation': f"Upgrade proficiency from Level {curr_prof} to {req_prof} via advanced modules and practical assessment."
            })

        # Sort: High priority first, then Medium, then Low
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        gap_items.sort(key=lambda x: (priority_order.get(x['priority'], 3), -x['proficiency_gap']))

        return gap_items
