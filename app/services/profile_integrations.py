"""
SkillMatch AI 3.0 — GitHub & LeetCode Profile Live Integration Service
Fetches real public developer telemetry from GitHub REST API and LeetCode public GraphQL API,
with transparent status labeling when offline or when a handle is not yet configured.
"""

import re
import requests
from typing import Dict, Any, Optional, List


class ProfileIntegrationService:
    """Integrates live GitHub and LeetCode telemetry without fabricating fake user credentials."""

    @staticmethod
    def _clean_handle(raw_val: Optional[str], domain_marker: str) -> str:
        val = (raw_val or "").strip().lstrip('@')
        if not val or val.lower() in ('none', 'null'):
            return ""
        m = re.search(rf'{re.escape(domain_marker)}/(?:u/)?([a-zA-Z0-9._-]+)', val, re.IGNORECASE)
        if m:
            return m.group(1).rstrip('./')
        return val.strip('/').rstrip('.')

    @classmethod
    def get_github_metrics(cls, username: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetches public GitHub stats and top repositories using the GitHub REST API.
        Cleanly distinguishes LIVE_API, OFFLINE_UNAVAILABLE, INVALID_HANDLE, and NOT_LINKED.
        """
        clean_user = cls._clean_handle(username, 'github.com')
        if not clean_user:
            return {
                'username': None,
                'status_mode': 'NOT_LINKED',
                'status_label': 'Not Linked',
                'status_color': 'secondary',
                'is_verified': False,
                'public_repos': 0,
                'stars_earned': 0,
                'followers': 0,
                'primary_languages': [],
                'top_repositories': [],
                'profile_url': None,
                'note': 'Add your GitHub username in Edit Profile or include github.com/username in your resume to verify repositories.'
            }

        headers = {'User-Agent': 'SkillMatch-AI-3.0', 'Accept': 'application/vnd.github+json'}
        try:
            u_resp = requests.get(f"https://api.github.com/users/{clean_user}", headers=headers, timeout=4.0)
            if u_resp.status_code == 404:
                return {
                    'username': clean_user,
                    'status_mode': 'INVALID_HANDLE',
                    'status_label': 'Handle Not Found',
                    'status_color': 'danger',
                    'is_verified': False,
                    'public_repos': 0,
                    'stars_earned': 0,
                    'followers': 0,
                    'primary_languages': [],
                    'top_repositories': [],
                    'profile_url': f"https://github.com/{clean_user}",
                    'note': f"No public GitHub account matched '@{clean_user}'. Please verify spelling."
                }
            if u_resp.status_code == 200:
                u_data = u_resp.json()
                repos_resp = requests.get(
                    f"https://api.github.com/users/{clean_user}/repos?sort=updated&per_page=15",
                    headers=headers,
                    timeout=4.0
                )
                repos_list = repos_resp.json() if repos_resp.status_code == 200 and isinstance(repos_resp.json(), list) else []

                total_stars = sum(int(r.get('stargazers_count', 0)) for r in repos_list)
                lang_counts: Dict[str, int] = {}
                for r in repos_list:
                    lang = r.get('language')
                    if lang:
                        lang_counts[lang] = lang_counts.get(lang, 0) + 1

                total_lang_repos = max(1, sum(lang_counts.values()))
                sorted_langs = sorted(lang_counts.items(), key=lambda kv: kv[1], reverse=True)[:4]
                primary_languages = [
                    f"{lang} ({round((cnt / total_lang_repos) * 100)}%)"
                    for lang, cnt in sorted_langs
                ] or ['Verified Public Code']

                sorted_repos = sorted(repos_list, key=lambda r: (r.get('stargazers_count', 0), r.get('updated_at', '')), reverse=True)[:3]
                top_repos = [
                    {
                        'name': r.get('name', 'repository'),
                        'stars': r.get('stargazers_count', 0),
                        'language': r.get('language') or 'Multi-Language',
                        'desc': r.get('description') or 'Public software engineering repository.',
                        'url': r.get('html_url') or f"https://github.com/{clean_user}"
                    }
                    for r in sorted_repos
                ]

                return {
                    'username': u_data.get('login', clean_user),
                    'status_mode': 'LIVE_API',
                    'status_label': 'Live Verified via GitHub API',
                    'status_color': 'success',
                    'is_verified': True,
                    'public_repos': int(u_data.get('public_repos', len(repos_list))),
                    'stars_earned': total_stars,
                    'followers': int(u_data.get('followers', 0)),
                    'primary_languages': primary_languages,
                    'top_repositories': top_repos,
                    'profile_url': u_data.get('html_url', f"https://github.com/{clean_user}"),
                    'note': 'Telemetry synchronized live from public GitHub API.'
                }
        except Exception:
            pass

        # Network unreachable or API rate-limited fallback — honest reporting
        return {
            'username': clean_user,
            'status_mode': 'OFFLINE_CACHED',
            'status_label': 'Handle Saved (Live Sync Pending Network)',
            'status_color': 'warning',
            'is_verified': False,
            'public_repos': 0,
            'stars_earned': 0,
            'followers': 0,
            'primary_languages': [],
            'top_repositories': [],
            'profile_url': f"https://github.com/{clean_user}",
            'note': f"GitHub handle '@{clean_user}' linked. Live repository sync requires active outbound internet access."
        }

    @classmethod
    def get_leetcode_metrics(cls, username: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetches public LeetCode solved problem counts and contest rating via LeetCode GraphQL API.
        Cleanly reports NOT_LINKED or OFFLINE_CACHED when unreachable rather than fabricating stats.
        """
        clean_user = cls._clean_handle(username, 'leetcode.com')
        if not clean_user:
            return {
                'username': None,
                'status_mode': 'NOT_LINKED',
                'status_label': 'Not Linked',
                'status_color': 'secondary',
                'is_verified': False,
                'total_solved': 0,
                'easy_solved': 0,
                'medium_solved': 0,
                'hard_solved': 0,
                'contest_rating': None,
                'ranking': None,
                'profile_url': None,
                'note': 'Add your LeetCode handle in Edit Profile or resume (leetcode.com/u/handle) to verify DSA counts.'
            }

        graphql_query = {
            "query": """
            query getUserProfile($username: String!) {
              matchedUser(username: $username) {
                username
                profile { ranking }
                submitStats {
                  acSubmissionNum {
                    difficulty
                    count
                  }
                }
              }
              userContestRanking(username: $username) {
                rating
                topPercentage
              }
            }
            """,
            "variables": {"username": clean_user}
        }

        try:
            resp = requests.post(
                "https://leetcode.com/graphql",
                json=graphql_query,
                headers={
                    'Content-Type': 'application/json',
                    'User-Agent': 'SkillMatch-AI-3.0',
                    'Referer': f'https://leetcode.com/u/{clean_user}/'
                },
                timeout=4.0
            )
            if resp.status_code == 200:
                payload = resp.json()
                matched = (payload.get('data') or {}).get('matchedUser')
                if not matched:
                    return {
                        'username': clean_user,
                        'status_mode': 'INVALID_HANDLE',
                        'status_label': 'Handle Not Found',
                        'status_color': 'danger',
                        'is_verified': False,
                        'total_solved': 0,
                        'easy_solved': 0,
                        'medium_solved': 0,
                        'hard_solved': 0,
                        'contest_rating': None,
                        'ranking': None,
                        'profile_url': f"https://leetcode.com/u/{clean_user}/",
                        'note': f"No public LeetCode user matched '@{clean_user}'."
                    }

                ac_list = (matched.get('submitStats') or {}).get('acSubmissionNum') or []
                counts = {item.get('difficulty'): int(item.get('count', 0)) for item in ac_list}
                contest = (payload.get('data') or {}).get('userContestRanking') or {}

                return {
                    'username': matched.get('username', clean_user),
                    'status_mode': 'LIVE_API',
                    'status_label': 'Live Verified via LeetCode',
                    'status_color': 'success',
                    'is_verified': True,
                    'total_solved': counts.get('All', 0),
                    'easy_solved': counts.get('Easy', 0),
                    'medium_solved': counts.get('Medium', 0),
                    'hard_solved': counts.get('Hard', 0),
                    'contest_rating': round(float(contest['rating'])) if contest.get('rating') else 'Unrated',
                    'ranking': f"#{(matched.get('profile') or {}).get('ranking', 'N/A'):,}" if isinstance((matched.get('profile') or {}).get('ranking'), int) else 'N/A',
                    'profile_url': f"https://leetcode.com/u/{clean_user}/",
                    'note': 'Verified live via LeetCode public GraphQL endpoint.'
                }
        except Exception:
            pass

        return {
            'username': clean_user,
            'status_mode': 'OFFLINE_CACHED',
            'status_label': 'Handle Saved (Live Sync Pending Network)',
            'status_color': 'warning',
            'is_verified': False,
            'total_solved': 0,
            'easy_solved': 0,
            'medium_solved': 0,
            'hard_solved': 0,
            'contest_rating': None,
            'ranking': None,
            'profile_url': f"https://leetcode.com/u/{clean_user}/",
            'note': f"LeetCode handle '@{clean_user}' linked. Live verification requires outbound network access."
        }

    @classmethod
    def extract_handles_from_resume(cls, resume_text: str) -> Dict[str, Optional[str]]:
        """Extracts real GitHub, LeetCode, and LinkedIn handles from resume text if present."""
        text = resume_text or ""
        github_match = re.search(r'github\.com/([a-zA-Z0-9._-]+)', text, re.IGNORECASE)
        leetcode_match = re.search(r'leetcode\.com/(?:u/)?([a-zA-Z0-9._-]+)', text, re.IGNORECASE)
        linkedin_match = re.search(r'(?:https?://)?(?:www\.)?(linkedin\.com/in/[a-zA-Z0-9._-]+/?)', text, re.IGNORECASE)

        return {
            'github': github_match.group(1) if github_match else None,
            'leetcode': leetcode_match.group(1) if leetcode_match else None,
            'linkedin_url': f"https://www.{linkedin_match.group(1)}" if linkedin_match else None
        }

    @classmethod
    def map_metrics_to_skill_endorsements(cls, leetcode_stats: Dict[str, Any], github_stats: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Derives skill endorsements strictly from verified live GitHub/LeetCode telemetry.
        """
        endorsements: List[Dict[str, Any]] = []

        if leetcode_stats.get('is_verified'):
            total_solved = leetcode_stats.get('total_solved', 0)
            if total_solved >= 200:
                endorsements.append({
                    'skill_name': 'Data Structures & Algorithms',
                    'endorsed_level': 4,
                    'badge': f'LeetCode Verified Solver ({total_solved} Solved)',
                    'evidence': f"Solved {total_solved} problems ({leetcode_stats.get('medium_solved', 0)} Medium, {leetcode_stats.get('hard_solved', 0)} Hard)."
                })
            elif total_solved >= 75:
                endorsements.append({
                    'skill_name': 'Data Structures & Algorithms',
                    'endorsed_level': 3,
                    'badge': f'LeetCode Active Solver ({total_solved} Solved)',
                    'evidence': f"Verified {total_solved} accepted submissions on LeetCode."
                })

        if github_stats.get('is_verified'):
            public_repos = github_stats.get('public_repos', 0)
            if public_repos >= 5:
                endorsements.append({
                    'skill_name': 'Git & GitHub',
                    'endorsed_level': 4 if public_repos >= 10 else 3,
                    'badge': 'Verified GitHub Contributor',
                    'evidence': f"{public_repos} public repositories verified via GitHub API ({github_stats.get('stars_earned', 0)} stars)."
                })
            langs = github_stats.get('primary_languages') or []
            if any('python' in l.lower() for l in langs):
                endorsements.append({
                    'skill_name': 'Python',
                    'endorsed_level': 4,
                    'badge': 'Public Python Codebase Verified',
                    'evidence': f"Primary GitHub stack includes {', '.join(langs[:2])}."
                })

        return endorsements
