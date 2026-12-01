"""
SkillMatch AI 3.0 — AI Mock Technical Interview Simulator Engine
Combines Scikit-Learn TF-IDF Cosine Similarity, boundary-safe technical concept matching,
and engineering trade-off depth grading against structured CSE rubrics.
"""

import re
from typing import Dict, Any, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class InterviewSimulator:
    """Grades candidate natural language interview answers across 10 core CSE topics."""

    QUESTIONS = {
        'dsa_cycle': {
            'category': 'Data Structures & Algorithms',
            'title': 'Data Structures: Linked List Cycle Detection & Removal',
            'rubric': [
                'Fast and slow pointer mechanics (Floyd Tortoise & Hare)',
                'Resetting one pointer to head to locate exact cycle entry node',
                'O(N) time complexity and O(1) auxiliary space trade-off vs HashSet'
            ],
            'keywords': ['slow', 'fast', 'pointer', 'floyd', 'cycle', 'o(n)', 'o(1)', 'meeting', 'head', 'null', 'next'],
            'model_answer': """Use two pointers moving at different speeds: slow moves 1 step per iteration, fast moves 2 steps.
1. If fast reaches NULL (or fast.next is NULL), there is no cycle.
2. If slow == fast inside the loop, a cycle is confirmed.
3. To locate and break the cycle: Keep slow at the meeting point and reset fast to head. Move both pointers 1 step at a time until they meet at the cycle start node (or track the previous node so slow.next = NULL).
Time Complexity: O(N), Auxiliary Space: O(1) — far better space efficiency than O(N) visited hash set."""
        },
        'dsa_lru': {
            'category': 'Data Structures & LLD',
            'title': 'System Design / DSA: Designing an O(1) LRU Cache',
            'rubric': [
                'HashMap for O(1) key-to-node lookup',
                'Doubly Linked List for O(1) eviction and move-to-front',
                'Thread safety / lock granularity for concurrent requests'
            ],
            'keywords': ['hashmap', 'dictionary', 'doubly linked list', 'o(1)', 'evict', 'capacity', 'head', 'tail', 'lock', 'concurrent'],
            'model_answer': """An O(1) Least Recently Used (LRU) cache combines two data structures:
1. A HashMap mapping cache keys directly to doubly linked list node pointers (delivering O(1) average lookup).
2. A Doubly Linked List storing nodes sorted by recency (dummy head = most recent, dummy tail = least recent).
Operations:
- On get(key): Look up in HashMap, unlink node in O(1), move to head, return value.
- On put(key, val): Update/insert at head; if size > capacity, evict node right before tail and delete its key from HashMap in O(1).
Concurrency note: Wrap mutations in a ReentrantLock or striped shard locks in multi-threaded backends."""
        },
        'dbms_acid': {
            'category': 'DBMS & Databases',
            'title': 'DBMS: ACID Properties & Index Write Throughput Overhead',
            'rubric': [
                'Clear definitions of Atomicity, Consistency, Isolation, Durability',
                'Write-Ahead Logging (WAL) role in Durability & crash recovery',
                'B-Tree index speed gain on reads vs I/O write amplification penalty'
            ],
            'keywords': ['atomicity', 'consistency', 'isolation', 'durability', 'index', 'b-tree', 'overhead', 'insert', 'update', 'wal', 'write', 'trade-off'],
            'model_answer': """ACID guarantees reliable relational transactions:
- Atomicity: All operations commit together or rollback cleanly.
- Consistency: Transitions preserve foreign keys, checks, and unique constraints.
- Isolation: Concurrent transactions do not corrupt intermediate uncommitted states.
- Durability: Committed writes survive hardware crashes via Write-Ahead Logs (WAL).
Index Write Trade-off: While B+Tree indexes speed up SELECT queries from O(N) table scans to O(log N) seeks, every INSERT, UPDATE, or DELETE must mutate and rebalance every secondary index on disk, lowering write throughput on heavy ingestion tables."""
        },
        'dbms_sql_opt': {
            'category': 'Databases & Backend',
            'title': 'DBMS: Diagnosing and Optimizing Slow Production SQL Queries',
            'rubric': [
                'EXPLAIN ANALYZE inspection (Seq Scan vs Index Scan)',
                'Composite indexes, selectivity, and avoiding N+1 query loops',
                'Partitioning, covering indexes, and caching read-heavy hot paths'
            ],
            'keywords': ['explain', 'analyze', 'index', 'seq scan', 'join', 'composite', 'n+1', 'covering', 'partition', 'cache', 'latency'],
            'model_answer': """To systematically optimize slow production SQL queries:
1. Run EXPLAIN ANALYZE to inspect the execution plan and spot full Sequential Scans, high-cost Nested Loops, or sort spills to disk.
2. Add targeted composite B-Tree indexes matching high-selectivity WHERE and ORDER BY predicates (following leftmost prefix order).
3. Eliminate N+1 query bugs by replacing loop queries with JOINs or batched IN clauses.
4. Select only required columns (avoid SELECT *) to enable Index-Only Scans, and offload frequent hot reads to Redis caching."""
        },
        'os_deadlock': {
            'category': 'Operating Systems',
            'title': 'Operating Systems: Deadlock Coffman Conditions & Avoidance',
            'rubric': [
                'All 4 Coffman conditions stated accurately',
                'Deadlock avoidance via Banker Algorithm safe-state check',
                'Practical lock ordering prevention in production code'
            ],
            'keywords': ['mutual exclusion', 'hold and wait', 'no preemption', 'circular wait', 'banker', 'safe state', 'resource', 'deadlock', 'mutex', 'order'],
            'model_answer': """A deadlock occurs when two or more processes wait indefinitely for resources held by each other.
4 Necessary Coffman Conditions:
1. Mutual Exclusion (resource held non-shareably)
2. Hold and Wait (process holds >=1 resource while waiting for more)
3. No Preemption (resources cannot be forcibly reclaimed)
4. Circular Wait (closed cycle of waiting processes)
Avoidance & Prevention: Dijkstra's Banker's Algorithm inspects allocations beforehand to guarantee a safe execution sequence. In production threads, prevent Circular Wait by imposing a strict global lock acquisition ordering or timeout-based tryLock."""
        },
        'net_browser': {
            'category': 'Computer Networks',
            'title': 'Computer Networks: Full Pipeline from URL Entry to Page Render',
            'rubric': [
                'DNS hierarchical resolution (Browser -> OS -> Recursive Resolver)',
                'TCP 3-Way Handshake (SYN, SYN-ACK, ACK) & TLS 1.3 Encryption',
                'HTTP request/response and Browser DOM/CSSOM layout rendering'
            ],
            'keywords': ['dns', 'ip', 'tcp', 'handshake', 'syn', 'ack', 'tls', 'ssl', 'http', 'get', 'server', 'render', 'dom', 'cssom'],
            'model_answer': """1. DNS Lookup: Browser and OS check local caches, then recursive resolvers fetch the server IP address.
2. TCP 3-Way Handshake: SYN -> SYN-ACK -> ACK synchronizes client and server sequence numbers.
3. TLS 1.3 Handshake: Exchanges certificates and establishes ephemeral Diffie-Hellman encrypted session keys.
4. HTTP Request: Browser sends encrypted HTTP GET over the socket via load balancer / reverse proxy.
5. Server Response: Application returns HTTP 200 OK HTML/JSON response.
6. Browser Render Engine: Constructs DOM & CSSOM trees, combines them into the Render Tree, and performs Layout and Paint."""
        },
        'sys_scaling': {
            'category': 'System Design',
            'title': 'System Design: Horizontal vs Vertical Scaling & Reverse Proxies',
            'rubric': [
                'Vertical scaling limits and Single Point of Failure (SPOF)',
                'Horizontal stateless scaling behind load balancers',
                'Reverse proxy roles: TLS termination, rate limiting, caching'
            ],
            'keywords': ['horizontal', 'vertical', 'scale out', 'scale up', 'load balancer', 'reverse proxy', 'nginx', 'stateless', 'redis', 'cache', 'availability'],
            'model_answer': """- Vertical Scaling (Scale Up): Upgrading CPU/RAM on a single machine. Simple initially, but constrained by hardware limits and vulnerable to a Single Point of Failure (SPOF).
- Horizontal Scaling (Scale Out): Running multiple stateless application instances behind a Load Balancer. Enables near-infinite elastic capacity and high fault tolerance.
- Reverse Proxy (NGINX / Envoy): Terminates SSL/TLS certificates, enforces rate limits, compresses payloads, serves static assets/caches, and distributes connections across healthy backend nodes."""
        },
        'backend_idempotency': {
            'category': 'Backend & FinTech Systems',
            'title': 'FinTech Backend: Designing Idempotent Payment APIs & Concurrency Control',
            'rubric': [
                'Unique Idempotency-Key storage & response replay',
                'Pessimistic / Optimistic locking or atomic updates to avoid double spend',
                'Representing currency in integer paise/cents instead of float'
            ],
            'keywords': ['idempotency', 'retry', 'duplicate', 'lock', 'atomic', 'transaction', 'redis', 'integer', 'paise', 'rollback', 'race condition'],
            'model_answer': """In payment gateways (Flipkart, Razorpay, PhonePe), unstable client networks trigger retries.
1. Require a client-generated UUID Idempotency-Key header stored uniquely in Redis/PostgreSQL. Retries with the same key return the stored result instead of executing a second debit.
2. Use atomic SQL transactional isolation (`BEGIN ... SELECT FOR UPDATE` or optimistic version columns) inside double-entry ledgers to eliminate race conditions.
3. Always store monetary amounts as integers (paise/cents) rather than binary floating-point numbers to eliminate rounding drift."""
        },
        'aiml_bias_var': {
            'category': 'AI & Machine Learning',
            'title': 'AI/ML: Bias-Variance Trade-off, Overfitting & Cross-Validation',
            'rubric': [
                'High Bias (Underfitting) vs High Variance (Overfitting) behavior',
                'L1/L2 Regularization, dropout, early stopping mitigation',
                'K-Fold Cross-Validation & Precision/Recall trade-offs on imbalanced classes'
            ],
            'keywords': ['bias', 'variance', 'overfitting', 'underfitting', 'regularization', 'l1', 'l2', 'cross-validation', 'precision', 'recall', 'generalization'],
            'model_answer': """- High Bias (Underfitting): Model is too simple to capture underlying patterns (high training and validation error).
- High Variance (Overfitting): Model memorizes training noise and fails to generalize on unseen data (low train error, high test error).
Mitigation: Apply L1 (Lasso) / L2 (Ridge) regularization, reduce model complexity, augment training data, or use K-Fold Cross-Validation for unbiased hyperparameter tuning. For imbalanced datasets, evaluate F1-score and ROC-AUC instead of raw accuracy."""
        },
        'behavioral_star': {
            'category': 'HR & Behavioral (STAR)',
            'title': 'Behavioral Interview: Handling Technical Disagreements or Production Bugs (STAR)',
            'rubric': [
                'Clear Situation & personal Task ownership ("I" not just "we")',
                'Data-driven Action taken objectively without blame',
                'Measurable Result and preventive retrospective improvements'
            ],
            'keywords': ['situation', 'task', 'action', 'result', 'root cause', 'benchmark', 'metric', 'team', 'resolved', 'documented', 'prevented'],
            'model_answer': """Structure with STAR:
- Situation: Describe the critical bug or architectural disagreement concisely (e.g., API latency spiking before launch).
- Task: Define your direct responsibility in diagnosing and proposing a fix.
- Action: Share objective benchmarks/logs you gathered, how you collaborated calmly with peers, implemented a targeted optimization, and rolled out tests.
- Result: State the quantifiable improvement (e.g., cut P95 latency by 45% and documented a CI check to prevent recurrence)."""
        }
    }

    @classmethod
    def evaluate_response(cls, q_key: str, student_answer: str) -> Dict[str, Any]:
        """
        Evaluates candidate interview answer using:
        1. Word-boundary concept keyword matching (45%)
        2. Scikit-Learn TF-IDF Cosine Similarity against model answer (30%)
        3. Engineering trade-off / Big-O reasoning check (15%)
        4. Structured depth & clarity (10%)
        """
        text = (student_answer or "").strip()
        lower_text = text.lower()
        words = re.findall(r'\b\w+\b', text)
        word_count = len(words)

        q_info = cls.QUESTIONS.get(q_key, cls.QUESTIONS['dsa_cycle'])
        target_keywords = q_info['keywords']

        if word_count < 12:
            return {
                'score': 22,
                'tfidf_similarity': 0.0,
                'verdict': 'Insufficient Depth',
                'verdict_badge': 'danger',
                'word_count': word_count,
                'feedback': 'Your answer is too brief for an interview panel. Walk through the mechanism step-by-step and mention complexity or edge-case trade-offs.',
                'matched_keywords': [],
                'missing_keywords': target_keywords[:5],
                'model_answer': q_info['model_answer'],
                'question_title': q_info['title']
            }

        # 1. Word-boundary-safe keyword matching (with safe plural/tense tolerance on multi-char terms)
        matched_kw: List[str] = []
        missing_kw: List[str] = []
        for kw in target_keywords:
            if len(kw) >= 4:
                stem = re.escape(kw[:-1]) + r'(?:y|ies|ied)' if kw.endswith('y') else re.escape(kw) + r'(?:e?s|ed|ing)?'
                pat = r'(?<![A-Za-z0-9])' + stem + r'(?![A-Za-z0-9])'
            else:
                pat = r'(?<![A-Za-z0-9])' + re.escape(kw) + r'(?![A-Za-z0-9])'
            if re.search(pat, lower_text):
                matched_kw.append(kw)
            else:
                missing_kw.append(kw)

        kw_ratio = len(matched_kw) / max(1, len(target_keywords))

        # 2. Scikit-Learn TF-IDF Cosine Similarity against model answer
        tfidf_sim = 0.0
        try:
            vec = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
            mat = vec.fit_transform([text, q_info['model_answer']])
            tfidf_sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
        except Exception:
            tfidf_sim = kw_ratio * 0.7

        # 3. Complexity / Trade-off / Metric Discussion check
        has_complexity = bool(re.search(r'\bo\([^)]+\)|\btime\b|\bspace\b|\bcomplexity\b|\btrade-?off|\btrades?\b|\blatency\b|\bconcurrent|\bfail|\bretry|\bretries\b', lower_text))
        tradeoff_bonus = 15 if has_complexity else 4

        # 4. Explanation depth & clarity check
        depth_bonus = 10 if word_count >= 55 else (7 if word_count >= 30 else 3)

        raw_score = int(round((kw_ratio * 45) + (min(1.0, tfidf_sim * 1.8) * 30) + tradeoff_bonus + depth_bonus))
        score = max(25, min(98, raw_score))

        if score >= 80:
            verdict = "Strong Hire (Exceeds Technical Bar)"
            verdict_badge = "success"
            feedback = "Excellent response! You articulated accurate terminology, sound architecture, and clear engineering trade-offs."
        elif score >= 65:
            verdict = "Hire (Meets Technical Bar)"
            verdict_badge = "primary"
            feedback = f"Solid foundational explanation ({round(tfidf_sim * 100)}% semantic alignment). Strengthen it further by incorporating: {', '.join(missing_kw[:3])}."
        else:
            verdict = "Needs Refinement (Borderline)"
            verdict_badge = "warning"
            feedback = f"Good starting thought, but interviewers expect deeper detail. Be sure to explicitly address: {', '.join(missing_kw[:4])} and time/space trade-offs."

        return {
            'score': score,
            'tfidf_similarity': round(tfidf_sim * 100, 1),
            'verdict': verdict,
            'verdict_badge': verdict_badge,
            'word_count': word_count,
            'feedback': feedback,
            'matched_keywords': matched_kw,
            'missing_keywords': missing_kw[:4],
            'model_answer': q_info['model_answer'],
            'question_title': q_info['title']
        }
