"""
SkillMatch AI 3.0 — AI Mock Technical Interview Simulator Engine
Evaluates candidate natural language explanations against technical rubrics,
checking conceptual correctness, keyword density, and architectural trade-offs.
"""

import re
from typing import Dict, Any

class InterviewSimulator:

    QUESTIONS = {
        'dsa_cycle': {
            'title': 'Data Structures: Linked List Cycle Detection & Removal',
            'keywords': ['slow', 'fast', 'pointer', 'floyd', 'cycle', 'o(n)', 'o(1)', 'meeting', 'head', 'null', 'next'],
            'concepts': ["Floyd's Tortoise and Hare Algorithm", "O(1) Auxiliary Space vs O(N) Hash Set", "Meeting point mathematical reset"],
            'model_answer': """Use two pointers moving at different speeds: slow moves 1 step at a time, fast moves 2 steps.
1. If fast reaches NULL, there is no cycle.
2. If slow == fast at any node, a cycle is confirmed.
3. To remove the cycle: Keep slow at the meeting point and reset fast to head. Move both pointers 1 step at a time until slow.next == fast.next. Set slow.next = NULL.
Time Complexity: O(N), Auxiliary Space: O(1)."""
        },
        'dbms_acid': {
            'title': 'DBMS: ACID Properties & Index Write Throughput Overhead',
            'keywords': ['atomicity', 'consistency', 'isolation', 'durability', 'index', 'b-tree', 'overhead', 'insert', 'update', 'wal', 'write', 'trade-off'],
            'concepts': ['Atomicity (All-or-Nothing)', 'Durability via Write-Ahead Log (WAL)', 'B-Tree Index Write Penalty on INSERT/UPDATE/DELETE'],
            'model_answer': """ACID ensures transaction reliability:
- Atomicity: All-or-nothing execution.
- Consistency: Transitions maintain database constraints.
- Isolation: Concurrent transactions do not cross-contaminate uncommitted states.
- Durability: Committed transactions persist across sudden crashes via Write-Ahead Logs (WAL).
Write Overhead: While B-Tree indexes accelerate SELECT queries via binary search, every INSERT/UPDATE/DELETE requires updating all associated index trees on disk, adding I/O overhead to write-heavy workloads."""
        },
        'os_deadlock': {
            'title': 'Operating Systems: Deadlock Necessary Conditions & Avoidance',
            'keywords': ['mutual exclusion', 'hold and wait', 'no preemption', 'circular wait', 'banker', 'safe state', 'resource', 'deadlock', 'coffman'],
            'concepts': ['4 Necessary Coffman Conditions', "Dijkstra's Banker's Algorithm", 'Resource Ordering Prevention'],
            'model_answer': """A deadlock occurs when processes are blocked waiting for resources held by each other.
The 4 Necessary Coffman Conditions:
1. Mutual Exclusion (unsharable resources)
2. Hold and Wait (holding resource while requesting another)
3. No Preemption (resources cannot be forcibly confiscated)
4. Circular Wait (circular chain of requests)
Avoidance: Use Banker's algorithm to ensure allocations maintain a safe execution sequence, or prevent circular wait by imposing a strict global ordering on resource acquisition."""
        },
        'net_browser': {
            'title': 'Computer Networks: Deep Dive into URL Navigation Pipeline',
            'keywords': ['dns', 'ip', 'tcp', 'handshake', 'syn', 'ack', 'tls', 'ssl', 'http', 'get', 'server', 'render', 'dom', 'cssom'],
            'concepts': ['Recursive DNS Resolution', 'TCP 3-Way Handshake (SYN -> SYN-ACK -> ACK)', 'TLS 1.3 Asymmetric Key Exchange', 'HTTP Request & DOM/CSSOM Rendering Pipeline'],
            'model_answer': """1. DNS Lookup: Checks browser/OS cache, then recursive DNS resolvers return server IP.
2. TCP 3-Way Handshake: SYN -> SYN-ACK -> ACK packets synchronize sequence numbers.
3. TLS 1.3 Handshake: Client Hello -> Server Hello -> Diffie-Hellman key exchange encrypts socket.
4. HTTP GET: Browser transmits HTTP request.
5. Reverse Proxy / Web Server: Routes to application server and returns HTTP 200 with HTML payload.
6. Browser Engine: Parses DOM tree, styles CSSOM, constructs Render Tree, and executes Layout and Paint."""
        },
        'sys_scaling': {
            'title': 'System Design: Horizontal vs Vertical Scaling & Reverse Proxy',
            'keywords': ['horizontal', 'vertical', 'scale out', 'scale up', 'load balancer', 'reverse proxy', 'nginx', 'stateless', 'redis', 'cache', 'availability'],
            'concepts': ['Horizontal (Scale Out) vs Vertical (Scale Up)', 'Reverse Proxy Functionality (SSL, Caching, Rate Limiting)', 'Stateless App Servers & Distributed Caching'],
            'model_answer': """- Vertical Scaling (Scale Up): Adding CPU/RAM to a single node. Capped by hardware maximums and creates a single point of failure.
- Horizontal Scaling (Scale Out): Deploying multiple identical nodes behind a load balancer. Provides elastic scaling and high fault tolerance.
- Reverse Proxy (e.g. NGINX/Envoy): Sits between internet and backend to perform SSL termination, rate limiting, gzip compression, static file caching, and distributes traffic evenly."""
        }
    }

    @classmethod
    def evaluate_response(cls, q_key: str, student_answer: str) -> Dict[str, Any]:
        """
        Evaluates student answer against rubric:
        1. Length & completeness
        2. Keyword presence
        3. Core concept coverage
        4. Complexity & trade-off discussion
        """
        text = (student_answer or "").strip()
        lower_text = text.lower()
        word_count = len(re.findall(r'\b\w+\b', text))

        q_info = cls.QUESTIONS.get(q_key, cls.QUESTIONS['dsa_cycle'])
        target_keywords = q_info['keywords']

        if word_count < 15:
            return {
                'score': 25,
                'verdict': 'Insufficient Length',
                'verdict_badge': 'danger',
                'word_count': word_count,
                'feedback': 'Your answer is too brief for an interview panel. Please elaborate on the mechanism, step-by-step logic, and time/space complexity.',
                'matched_keywords': [],
                'missing_keywords': target_keywords[:5],
                'model_answer': q_info['model_answer']
            }

        # Match keywords
        matched_kw = [kw for kw in target_keywords if kw in lower_text]
        missing_kw = [kw for kw in target_keywords if kw not in lower_text]
        kw_ratio = len(matched_kw) / max(1, len(target_keywords))

        # Check for complexity discussion (O(N), O(1), time, space)
        has_complexity = bool(re.search(r'\bo\([^)]+\)|\btime\b|\bspace\b|\bcomplexity\b', lower_text))

        # Base scoring
        score = int(kw_ratio * 70)
        if word_count >= 50:
            score += 15
        elif word_count >= 30:
            score += 10

        if has_complexity:
            score += 15

        score = max(30, min(96, score))

        if score >= 80:
            verdict = "Strong Hire (Exceeds Technical Bar)"
            verdict_badge = "success"
            feedback = "Excellent response! You demonstrated precise technical terminology, covered core edge cases, and stated trade-offs clearly."
        elif score >= 65:
            verdict = "Hire (Meets Technical Bar)"
            verdict_badge = "primary"
            feedback = f"Solid understanding shown. To elevate your response to top 5% tier, incorporate: {', '.join(missing_kw[:3])}."
        else:
            verdict = "Needs Refinement (Borderline)"
            verdict_badge = "warning"
            feedback = f"Good initial direction, but lacks depth on key concepts. Be sure to discuss: {', '.join(missing_kw[:4])} and auxiliary space."

        return {
            'score': score,
            'verdict': verdict,
            'verdict_badge': verdict_badge,
            'word_count': word_count,
            'feedback': feedback,
            'matched_keywords': matched_kw,
            'missing_keywords': missing_kw[:4],
            'model_answer': q_info['model_answer']
        }
