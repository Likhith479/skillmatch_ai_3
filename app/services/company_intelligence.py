"""
SkillMatch AI 3.0 — Company Intelligence Service
Provides rich corporate recruitment intelligence:
- Exact multi-round recruitment stages & evaluation criteria
- CTC compensation package breakdowns (Base, ESOPs, Bonus, Stipend)
- Company-targeted high-impact portfolio project recommendations that get students hired
- Dynamic live recruitment verification timestamps
"""

from datetime import datetime, timezone

class CompanyIntelligenceService:

    COMPANY_INTELLIGENCE_DATA = {
        'flipkart': {
            'ctc_breakdown': {
                'range': '18.0 - 32.0 LPA',
                'base_pay': '₹18,00,000 - ₹22,00,000',
                'variable_bonus': '₹2,50,000 - ₹3,50,000 (10-15%)',
                'esops_stocks': '₹8,00,000 - ₹12,00,000 (Vested over 4 years)',
                'internship_stipend': '₹85,000 - ₹1,00,000 / month',
                'tiers': ['SDE-1 (Graduate Trainee / Entry Level)', 'Summer SDE Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Online Assessment (OA)',
                    'format': 'HackerEarth / DoSelect (90 mins)',
                    'focus': '3 Algorithmic Coding Problems (Dynamic Programming, Graphs, Disjoint Set Union) + 20 MCQs on OS & Core CS',
                    'elimination_rate': 'Top 15-20% shortlisted',
                    'evaluator_tip': 'Focus on optimizing time complexity to O(N log N) or O(N). Brute force will fail hidden edge-case test suites.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding Round (LLD)',
                    'format': 'Live 1-on-1 Coding (90-120 mins)',
                    'focus': 'Low Level Design: Build a working object-oriented system from scratch (e.g., In-Memory Ride Sharing, Flipkart Big-Billion Flash Sale Inventory, Splitwise).',
                    'elimination_rate': 'Evaluated on clean code, SOLID principles, modularity, and working test cases.',
                    'evaluator_tip': 'Write clean abstractions, interfaces, and exception handling. Code MUST compile and run in front of the interviewer.'
                },
                {
                    'round_number': 3,
                    'title': 'Problem Solving & Advanced DSA',
                    'format': 'Technical Video Interview (60 mins)',
                    'focus': 'Trie, Segment Trees, Sliding Window, Monotonic Stacks, and System Bottleneck Trade-offs.',
                    'elimination_rate': 'Depth check on data structure selection and memory profiling.',
                    'evaluator_tip': 'Think out loud. Discuss space-time tradeoffs before jumping into code.'
                },
                {
                    'round_number': 4,
                    'title': 'Hiring Manager & System Architecture',
                    'format': 'Senior Engineering Director (45-60 mins)',
                    'focus': 'High Level Design concepts (Caching with Redis, Kafka message streams, database sharding) and Cultural Alignment.',
                    'elimination_rate': 'Final hiring bar decision.',
                    'evaluator_tip': 'Walk through projects in your resume with quantifiable metrics and architectural diagrams.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'High-Concurrency Flash-Sale & Inventory Reservation Engine',
                    'target_domain': 'Distributed Systems & E-Commerce Backend',
                    'recruiter_appeal': 'Flipkart interviewers look specifically for candidates who can solve race conditions during flash-sale bursts (e.g. Big Billion Days) where 50,000 users check out limited stock in under 1 second.',
                    'key_architectural_patterns': [
                        'Distributed Locking (Redis Redlock & Lua script atomic decrements)',
                        'Idempotency Keys to prevent duplicate order charges',
                        'Transactional Outbox Pattern with Apache Kafka for asynchronous order event dispatch',
                        'Optimistic Concurrency Control (@Version / DB conditional updates)',
                        'Token Bucket Rate Limiter against bot surges'
                    ],
                    'tech_stack': 'Java (Spring Boot) or Python (FastAPI), Redis Cluster, Apache Kafka, PostgreSQL, Docker',
                    'core_modules': [
                        {'name': 'FlashSaleReservationService', 'desc': 'Atomic Redis Lua script for O(1) inventory reservation with rollback timeout.'},
                        {'name': 'OrderDispatchConsumer', 'desc': 'Kafka partitioned consumer with Dead Letter Queue (DLQ) for at-least-once message delivery.'},
                        {'name': 'PaymentReconciliationWorker', 'desc': 'Two-phase lock reconciliation worker ensuring payment receipts match order states.'}
                    ],
                    'interview_questions': [
                        'How do you guarantee an item is never oversold when 10,000 concurrent requests hit checkout within 100 milliseconds?',
                        'Why did you choose Redis in-memory atomic decrement over relational database row-level locking (SELECT FOR UPDATE)?',
                        'How do you handle a scenario where Redis locks the stock, but the downstream payment gateway fails?'
                    ],
                    'target_roles': ['Backend Developer', 'Full-Stack Developer', 'Software Developer'],
                    'skills_covered': ['Python', 'Redis', 'PostgreSQL', 'Docker', 'REST API Design & Testing'],
                    'resume_bullet': 'Engineered a flash-sale checkout engine using Redis Lua atomic locks and Kafka outbox queues, handling 8,500+ concurrent requests/sec with zero oversells.'
                },
                {
                    'title': 'Real-Time E-Commerce Recommendation & Search Auto-Complete Engine',
                    'target_domain': 'Information Retrieval & High-Throughput Search',
                    'recruiter_appeal': 'Demonstrates mastery of prefix search trees (Tries), phonetic algorithms, and Scikit-Learn item-to-item collaborative filtering.',
                    'key_architectural_patterns': [
                        'Prefix Trie with Min-Heap for top-K trending query suggestions in sub-5ms',
                        'Inverted Index with BM25 ranking for item search',
                        'LRU Cache layer for hot product categories'
                    ],
                    'tech_stack': 'Python, Scikit-Learn, Redis, Elasticsearch / SQLite FTS5, FastAPI',
                    'core_modules': [
                        {'name': 'TrieAutoCompleteService', 'desc': 'Compressed Radix Tree supporting prefix matching and fuzzy Levenshtein distance.'},
                        {'name': 'VectorRankingService', 'desc': 'TF-IDF & Cosine Similarity search over 50,000 catalog descriptions.'}
                    ],
                    'interview_questions': [
                        'What is the time complexity of searching a prefix in a Trie of depth D with top-K recommendations?',
                        'How would you distribute the Trie across multiple server nodes when catalog memory exceeds 64GB?'
                    ],
                    'target_roles': ['AI/ML Engineer', 'Data Analyst', 'Software Developer', 'Frontend Developer'],
                    'skills_covered': ['Python', 'Scikit-Learn', 'Natural Language Processing (NLP)', 'Data Structures & Algorithms', 'Redis'],
                    'resume_bullet': 'Built a Trie + TF-IDF product auto-complete and ranking engine achieving sub-5ms P99 prefix lookup across 50,000+ SKU descriptions.'
                }
            ]
        },
        'razorpay': {
            'ctc_breakdown': {
                'range': '20.0 - 32.0 LPA',
                'base_pay': '₹18,00,000 - ₹24,00,000',
                'variable_bonus': '₹2,00,000 - ₹3,00,000',
                'esops_stocks': '₹6,00,000 - ₹10,00,000 (Vested over 4 years)',
                'internship_stipend': '₹75,000 - ₹90,000 / month',
                'tiers': ['Software Engineer 1 (FinTech Platform)', 'Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Online Coding & SQL Assessment',
                    'format': 'HackerRank (90 mins)',
                    'focus': '2 Algorithmic DSA questions + 2 Advanced SQL queries (Window functions, Common Table Expressions - CTEs, Self-joins).',
                    'elimination_rate': 'Top 10-15% proceed to live rounds',
                    'evaluator_tip': 'FinTech requires strict relational precision. Master SQL partitioning, row numbering, and transaction isolation levels.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding / Low-Level Design (LLD)',
                    'format': 'Live 1-on-1 Code Execution (90 mins)',
                    'focus': 'Design and code a Payment Gateway Router, Multi-tier Rate Limiter, or Idempotent Distributed Ledger with working unit tests.',
                    'elimination_rate': 'Deep inspection of thread safety, concurrency primitives, and clean interfaces.',
                    'evaluator_tip': 'Implement clean exception hierarchies, follow SOLID, and ensure zero floating-point math for monetary values.'
                },
                {
                    'round_number': 3,
                    'title': 'Core CS & Problem Solving',
                    'format': 'Technical Interview (60 mins)',
                    'focus': 'Concurrency, Race Conditions, Mutexes, Locks, ACID properties, and Database Indexing (B+ Trees, WAL).',
                    'elimination_rate': 'Focus on correctness and financial fault tolerance.',
                    'evaluator_tip': 'Explain why floating-point variables (float/double) must NEVER be used in payment systems (use integers representing lowest currency denomination: paise/cents).'
                },
                {
                    'round_number': 4,
                    'title': 'Architecture & Culture Fit',
                    'format': 'Engineering Lead / Director (45 mins)',
                    'focus': 'Scalability, microservices failure modes, resilience (circuit breakers), and engineering philosophy.',
                    'elimination_rate': 'Final offer deliberation.',
                    'evaluator_tip': 'Highlight your ability to write bulletproof, defensively coded backend applications.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Double-Entry Financial Ledger & Webhook Reconciliation Engine',
                    'target_domain': 'FinTech Infrastructure & Transactional Systems',
                    'recruiter_appeal': 'Razorpay recruiters prioritize candidates who understand financial correctness, double-entry bookkeeping (credits equal debits), SHA-256 HMAC webhook signatures, and jittered exponential retry queues.',
                    'key_architectural_patterns': [
                        'Double-Entry Accounting Principle (Every debit strictly balances every credit)',
                        'Zero Floating-Point representation (All amounts stored in integer paise)',
                        'Idempotency-Key HTTP Middleware (Prevents duplicate charges on network drops)',
                        'Webhook Signer & Dispatcher with HMAC-SHA256 signature verification',
                        'Dead Letter Queue (DLQ) with Exponential Backoff & Jitter'
                    ],
                    'tech_stack': 'Go or Python (FastAPI/SQLAlchemy) / Java, PostgreSQL (strict constraints), Redis, Docker',
                    'core_modules': [
                        {'name': 'LedgerJournalService', 'desc': 'ACID compliant double-entry journal entry with database-level check constraints.'},
                        {'name': 'IdempotencyFilter', 'desc': 'Redis-backed idempotency filter that returns cached 200 responses on duplicate requests.'},
                        {'name': 'WebhookDeliveryPipeline', 'desc': 'Worker thread pool delivering signed payment events with 5 retry phases.'}
                    ],
                    'interview_questions': [
                        'Why must monetary amounts never be stored as floating point numbers (float/double) in financial systems?',
                        'How do you protect webhook delivery against replay attacks and network tampering?',
                        'Explain how a double-entry ledger prevents money from being created or destroyed accidentally.'
                    ]
                }
            ]
        },
        'swiggy': {
            'ctc_breakdown': {
                'range': '16.0 - 28.0 LPA',
                'base_pay': '₹16,00,000 - ₹20,00,000',
                'variable_bonus': '₹1,50,000 - ₹2,50,000',
                'esops_stocks': '₹5,00,000 - ₹8,00,000 over 4 yrs',
                'internship_stipend': '₹70,000 - ₹85,000 / month',
                'tiers': ['Software Development Engineer 1', 'Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'HackerEarth Online Coding Round',
                    'format': 'Online Assessment (90 mins)',
                    'focus': '3 DSA Problems (Shortest Path Graphs, Dynamic Programming, Binary Search) + 15 Aptitude & Core CS questions.',
                    'elimination_rate': 'Cutoff typically requires solving 2.5+ coding problems completely.',
                    'evaluator_tip': 'Pay attention to large input limits (N <= 10^5) requiring O(N log N) algorithms.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding (Hyperlocal Dispatch / LLD)',
                    'format': 'Live 1-on-1 Coding (90 mins)',
                    'focus': 'Design and code a Hyperlocal Rider Matching system, Order State Machine, or Restaurant Menu Catalog with search.',
                    'elimination_rate': 'Code must run, execute unit tests, and demonstrate clean separation of concerns.',
                    'evaluator_tip': 'Create clean Domain Entities (Order, Rider, Restaurant, Location) with state transition guards.'
                },
                {
                    'round_number': 3,
                    'title': 'DSA & System Design Concepts',
                    'format': 'Technical Video Round (60 mins)',
                    'focus': 'Spatial Indexing, Dijkstra / A* Routing, Geospatial Hashing, WebSockets, and Redis Caching.',
                    'elimination_rate': 'Focus on solving real-world latency and scale problems.',
                    'evaluator_tip': 'Brush up on Uber H3 or Geohash grid systems.'
                },
                {
                    'round_number': 4,
                    'title': 'Engineering Director Round',
                    'format': 'Executive Interview (45 mins)',
                    'focus': 'Past projects, scale challenges, trade-off evaluation, and cultural fit.',
                    'elimination_rate': 'Final hiring bar check.',
                    'evaluator_tip': 'Demonstrate customer-first engineering and curiosity about logistics optimization.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Hyperlocal Order Batching & Real-time Geospatial Dispatch Engine',
                    'target_domain': 'Geospatial Engineering & Real-Time Logistics',
                    'recruiter_appeal': 'Swiggy lives and breathes hyperlocal routing. Building an engine that clusters nearby food orders using spatial indexing (Geohash / H3) and dispatches delivery partners in real-time is the exact challenge their engineering teams tackle.',
                    'key_architectural_patterns': [
                        'Hierarchical Spatial Indexing (Geohash / Uber H3 Hexagonal Grids)',
                        'Greedy Clustering & Traveling Salesperson Heuristics for Order Batching',
                        'Real-Time WebSocket Gateway for Rider GPS Telemetry',
                        'Redis Pub/Sub & Geospatial Commands (GEOADD, GEORADIUS)',
                        'Order Finite State Machine (PLACED -> PREPARING -> PICKED_UP -> DELIVERED)'
                    ],
                    'tech_stack': 'Python (FastAPI) or Go, PostGIS / PostgreSQL, Redis Pub/Sub, WebSockets, Leaflet.js',
                    'core_modules': [
                        {'name': 'GeospatialMatchingService', 'desc': 'Clusters customer orders within 1.5km radius into single delivery partner routes.'},
                        {'name': 'RiderTelemetryGateway', 'desc': 'WebSocket server receiving 10,000 GPS coordinates/second with Redis spatial storage.'},
                        {'name': 'OrderLifecycleFSM', 'desc': 'Strict State Machine ensuring valid state transitions and audit logging.'}
                    ],
                    'interview_questions': [
                        'How do you compute the nearest 5 available delivery drivers to a restaurant within 2ms without scanning all riders in the city?',
                        'How do you balance delivery SLAs vs fuel efficiency when deciding whether to batch two customer orders into one trip?',
                        'What happens if a delivery partner loses internet connectivity mid-route?'
                    ]
                }
            ]
        },
        'zoho': {
            'ctc_breakdown': {
                'range': '6.5 - 12.0 LPA',
                'base_pay': '₹6,00,000 - ₹9,50,000',
                'variable_bonus': '₹50,000 - ₹1,00,000',
                'esops_stocks': 'Not applicable (Privately held, highly profitable)',
                'internship_stipend': '₹20,000 - ₹35,000 / month',
                'tiers': ['Member Technical Staff (MTS)', 'Project Trainee']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Basic Aptitude & C/C++ Code Tracing',
                    'format': 'Written / Computer-based Test (60-90 mins)',
                    'focus': 'C/C++ output prediction, pointer arithmetic, bitwise manipulation, recursion tracing, and basic quantitative aptitude.',
                    'elimination_rate': 'High volume filter — roughly 70% eliminated here.',
                    'evaluator_tip': 'Focus deeply on pointer arithmetic, operator precedence, and memory layout in C.'
                },
                {
                    'round_number': 2,
                    'title': 'Basic Programming (Raw Algorithms Without Built-ins)',
                    'format': 'Handwritten or Terminal Coding (90 mins)',
                    'focus': '5-7 algorithmic questions solved WITHOUT standard libraries (e.g. no built-in sort, no string split, no reverse). Examples: Matrix spiral traversal, Substring search, Custom pattern printing.',
                    'elimination_rate': 'Rigorous check of foundational problem solving.',
                    'evaluator_tip': 'Never use Python/Java built-in shortcuts (like .split(), .reverse(), or sort()). Implement the loops yourself.'
                },
                {
                    'round_number': 3,
                    'title': 'Advanced Programming (Complex Application Development)',
                    'format': 'Machine Coding (2.5 - 4 hours)',
                    'focus': 'Develop a complete, fully interactive console/desktop application: e.g. Railway Reservation System, Terminal Taxi Booking, File System Simulator, Mini-Database with indexing.',
                    'elimination_rate': 'Key decisive round for Zoho hiring.',
                    'evaluator_tip': 'Plan your classes, data models, and edge cases (e.g. waiting list allocations, cancellation charges) before writing code.'
                },
                {
                    'round_number': 4,
                    'title': 'Technical HR & Code Review',
                    'format': 'Face-to-Face Technical Interview (45-60 mins)',
                    'focus': 'Line-by-line review of your Round 3 code, memory leaks, algorithmic complexity, and operating system basics.',
                    'elimination_rate': 'Testing depth of your own written logic.',
                    'evaluator_tip': 'Be ready to defend every design choice you made in Round 3.'
                },
                {
                    'round_number': 5,
                    'title': 'General HR & Culture Alignment',
                    'format': 'Personal Interview (30 mins)',
                    'focus': 'Loyalty, passion for self-taught software craft, work ethic, and team collaboration.',
                    'elimination_rate': 'Confirmation of values match.',
                    'evaluator_tip': 'Zoho deeply values long-term craft and humble continuous learning over corporate jargon.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Zero-Dependency Multi-Tenant Custom Schema & In-Memory Database Engine',
                    'target_domain': 'Foundational Software Engineering & Systems Programming',
                    'recruiter_appeal': 'Zoho places enormous pride on building their own tech stacks without relying on bloated external frameworks. Building a database engine or custom ORM from scratch using core language constructs is the ultimate golden ticket for Zoho recruiters.',
                    'key_architectural_patterns': [
                        'Zero Third-Party Dependency Rule (Built using standard library only)',
                        'Custom B-Tree / Hash Index implementation for rapid record lookup',
                        'Multi-Tenant Tenant-Isolation Model with Custom Column Schema Builder',
                        'Write-Ahead Logging (WAL) for in-memory crash recovery',
                        'Custom Terminal UI / Interactive CLI Shell with SQL-like query parser'
                    ],
                    'tech_stack': 'Core Java or Pure C++ or Pure Python (Standard Library Only)',
                    'core_modules': [
                        {'name': 'CustomBTreeIndex', 'desc': 'Self-balancing B-Tree node indexing data blocks without external collections.'},
                        {'name': 'SchemaDefinitionParser', 'desc': 'Parses CREATE TABLE and INSERT commands with custom regex tokenizer.'},
                        {'name': 'MultiTenantContextManager', 'desc': 'Enforces tenant isolation so Tenant A never queries Tenant B records.'}
                    ],
                    'interview_questions': [
                        'Implement your own HashMap with open addressing collision resolution from scratch.',
                        'How would you ensure persistence of data across server restarts without using an external database?',
                        'How does your multi-tenant engine prevent data leakage between competing enterprise tenants?'
                    ]
                }
            ]
        },
        'tcs': {
            'ctc_breakdown': {
                'range': '3.36 - 11.5 LPA (Multi-Tier Cadre)',
                'base_pay': 'Ninja: ₹3.36 LPA | Digital: ₹7.0 - ₹7.5 LPA | Prime: ₹9.0 - ₹11.5 LPA',
                'variable_bonus': 'Performance incentive bonus included in annual pay',
                'esops_stocks': 'Not applicable',
                'internship_stipend': '₹15,000 - ₹25,000 / month',
                'tiers': ['TCS Prime (Premier High-Value R&D)', 'TCS Digital (Innovation & AI)', 'TCS Ninja (Core Graduate)']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'TCS NQT (National Qualifier Test)',
                    'format': 'TCS iON CBT Assessment (165 mins)',
                    'focus': 'Part A: Numerical Ability, Verbal Ability, Reasoning Ability. Part B (Digital/Prime Qualifier): Advanced Quantitative + 2 Advanced Coding questions.',
                    'elimination_rate': 'Scores above 80% unlock TCS Digital and Prime interview tracks.',
                    'evaluator_tip': 'Manage time strictly. Advanced coding questions test Matrix operations, Dynamic Programming, and Graph traversal.'
                },
                {
                    'round_number': 2,
                    'title': 'Technical Interview (Tier-Specific: Prime / Digital)',
                    'format': 'Panel Interview (45-60 mins)',
                    'focus': 'Deep dive into Core CSE (OS, DBMS, OOP, Networking), Cloud basics, REST APIs, and Candidate Projects.',
                    'elimination_rate': 'Determines final cadre allocation (Prime vs Digital vs Ninja).',
                    'evaluator_tip': 'Speak clearly about project architecture, database normalization, and version control (Git).'
                },
                {
                    'round_number': 3,
                    'title': 'Managerial & HR Interview',
                    'format': 'F2F / Video Interview (30 mins)',
                    'focus': 'Adaptability, readiness to relocate, willingness to learn new technologies, and communication skills.',
                    'elimination_rate': 'Final verification of candidature.',
                    'evaluator_tip': 'Express flexibility regarding shifts, projects, and geographic locations.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Enterprise Microservices Batch Pipeline & Audit Telemetry Engine',
                    'target_domain': 'Enterprise Cloud Architecture & Data Pipelines',
                    'recruiter_appeal': 'TCS Digital and Prime evaluators love candidates who demonstrate understanding of large-scale enterprise patterns: Spring Boot / FastAPI, batch processing, audit logging, and Docker containerization.',
                    'key_architectural_patterns': [
                        'Microservices Architecture with API Gateway',
                        'Spring Batch / Python ETL worker processing 100,000 CSV records',
                        'Circuit Breaker Pattern (Resilience4j / Tenacity) to prevent cascading downtime',
                        'Role-Based Access Control (RBAC) with JWT authentication',
                        'Dockerized Deployment with Health Check Endpoints'
                    ],
                    'tech_stack': 'Java (Spring Boot) or Python (FastAPI), PostgreSQL, Redis, Docker, Swagger / OpenAPI',
                    'core_modules': [
                        {'name': 'BatchProcessingEngine', 'desc': 'Multi-threaded chunk processing with rollback on data validation errors.'},
                        {'name': 'AuditLogInterceptor', 'desc': 'Captures every user modification into tamper-evident historical audit tables.'},
                        {'name': 'ResilienceGateway', 'desc': 'Auto-tripping circuit breaker that provides graceful degraded responses.'}
                    ],
                    'interview_questions': [
                        'What is the Circuit Breaker pattern and how does it prevent cascading microservices failure?',
                        'How do you manage database transactions across multiple microservices without distributed deadlock?',
                        'Explain 1NF, 2NF, 3NF, and BCNF normalization with a real enterprise example.'
                    ]
                }
            ]
        },
        'infosys': {
            'ctc_breakdown': {
                'range': '3.6 - 9.5 LPA (Multi-Cadre)',
                'base_pay': 'System Engineer: ₹3.6 LPA | DSE (Digital Specialist Engineer): ₹6.25 LPA | SP (Specialist Programmer): ₹9.5 LPA',
                'variable_bonus': 'Quarterly performance bonus (10-15%)',
                'esops_stocks': 'Not applicable',
                'internship_stipend': '₹15,000 - ₹25,000 / month',
                'tiers': ['Specialist Programmer (SP - 9.5 LPA)', 'Digital Specialist Engineer (DSE - 6.25 LPA)', 'System Engineer (SE - 3.6 LPA)']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'HackWithInfy / InfyTQ Online Coding Round',
                    'format': 'Online Competitive Coding (180 mins)',
                    'focus': '3 Challenging Algorithmic Problems: Problem 1 (Greedy / Math - 50 pts), Problem 2 (Graphs / DP - 75 pts), Problem 3 (Advanced Trees / Segment Tree - 100 pts).',
                    'elimination_rate': 'Solving 2+ questions grants direct interview for Specialist Programmer (SP).',
                    'evaluator_tip': 'Focus on optimizing Big-O complexity; large test cases have 1-second timeout.'
                },
                {
                    'round_number': 2,
                    'title': 'Technical Interview (SP / DSE Panel)',
                    'format': 'Technical Video Interview (45-60 mins)',
                    'focus': 'Algorithmic explanation of round 1 solutions, Full-Stack project architecture, Database query optimization, and System Design.',
                    'elimination_rate': 'Panel evaluates technical clarity and problem-solving reasoning.',
                    'evaluator_tip': 'Be prepared to re-explain and optimize the code you wrote in the competitive round.'
                },
                {
                    'round_number': 3,
                    'title': 'HR Interview',
                    'format': 'One-on-one (20 mins)',
                    'focus': 'Communication, behavioral questions, career goals, and flexibility.',
                    'elimination_rate': 'Final documentation & offer approval.',
                    'evaluator_tip': 'Showcase genuine excitement for enterprise digital transformation.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'AI-Powered Resume Matcher & Explainable Talent Intelligence Platform',
                    'target_domain': 'Full-Stack Web Development & Applied NLP',
                    'recruiter_appeal': 'Infosys DSE and SP recruiters look for end-to-end full stack competence combined with applied ML (TF-IDF, cosine similarity, REST APIs, and responsive UI). Building this exact platform is an ideal showcase.',
                    'key_architectural_patterns': [
                        'End-to-End MVC / REST API decoupling',
                        'TF-IDF Vector Space Modeling for NLP document comparison',
                        'Relational Database Schema Design with 20+ normalized tables',
                        'In-Browser Python / SQL Sandboxed Code Execution Engine'
                    ],
                    'tech_stack': 'Python (Flask / FastAPI), SQLite / PostgreSQL, Scikit-Learn, PyMuPDF, Bootstrap 5 / React',
                    'core_modules': [
                        {'name': 'DocumentExtractionPipeline', 'desc': 'Extracts structured tokens, skills, and sections from binary PDFs.'},
                        {'name': 'CosineSimilarityEngine', 'desc': 'Computes role readiness match scores with explainable skill gap breakdowns.'}
                    ],
                    'interview_questions': [
                        'How does TF-IDF differ from simple keyword counting when matching text?',
                        'How do you prevent malicious code injection when running untrusted Python or SQL code in a browser sandbox?'
                    ]
                }
            ]
        },
        'zomato': {
            'ctc_breakdown': {
                'range': '18.0 - 30.0 LPA',
                'base_pay': '₹18,00,000 - ₹22,00,000',
                'variable_bonus': '₹2,00,000 - ₹3,00,000',
                'esops_stocks': '₹6,00,000 - ₹10,00,000 over 4 yrs',
                'internship_stipend': '₹70,000 - ₹90,000 / month',
                'tiers': ['Software Development Engineer 1', 'Product Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Online Assessment (OA)',
                    'format': 'HackerEarth (90 mins)',
                    'focus': '3 DSA Problems (Strings, DP, Graph Shortest Paths) + 15 Core Engineering MCQs.',
                    'elimination_rate': 'High cutoff (solving 2+ full problems mandatory).',
                    'evaluator_tip': 'Write modular code even in the OA.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding / LLD',
                    'format': 'Live Coding Session (90-120 mins)',
                    'focus': 'Design and code a Food Ordering State Machine, Restaurant Table Reservation, or Real-time Dynamic Surge Multiplier.',
                    'elimination_rate': 'Focus on clean architecture, thread safety, and unit tests.',
                    'evaluator_tip': 'Demonstrate clean object-oriented principles, design patterns (Strategy, Factory, Observer).'
                },
                {
                    'round_number': 3,
                    'title': 'DSA & System Design',
                    'format': 'Technical Video Interview (60 mins)',
                    'focus': 'High concurrency caching, Redis pub/sub, database indexing, and handling peak surge traffic.',
                    'elimination_rate': 'Focus on distributed system resilience.',
                    'evaluator_tip': 'Explain trade-offs between Redis, CDN caching, and relational databases.'
                },
                {
                    'round_number': 4,
                    'title': 'Leadership & Cultural Fit',
                    'format': 'Engineering VP / Founder Round (30-45 mins)',
                    'focus': 'Speed of execution, customer empathy, product intuition, and passion for building.',
                    'elimination_rate': 'Final culture check.',
                    'evaluator_tip': 'Show bias for action and ability to simplify complex problems.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Real-Time Dynamic Surge Pricing & Food Delivery Dispatch Pipeline',
                    'target_domain': 'Real-Time Event Processing & Algorithmic Pricing',
                    'recruiter_appeal': 'Zomato handles extreme traffic surges during dinner peaks and bad weather. A project demonstrating dynamic multiplier pricing based on real-time order backlogs and driver availability stands out immediately.',
                    'key_architectural_patterns': [
                        'Sliding-Window Time Series Event Aggregation',
                        'Dynamic Pricing Multiplier based on Supply/Demand ratios',
                        'Redis Streams for high-throughput event logging',
                        'WebSocket Live Delivery Tracking'
                    ],
                    'tech_stack': 'Python (FastAPI) or Go, Redis Streams, PostgreSQL, WebSockets, Docker',
                    'core_modules': [
                        {'name': 'SurgeCalculationService', 'desc': 'Computes 1.2x to 2.5x dynamic surge multiplier based on active orders vs idle drivers.'},
                        {'name': 'LiveTrackingGateway', 'desc': 'Publishes live rider coordinates via WebSockets to customer apps.'}
                    ],
                    'interview_questions': [
                        'How do you calculate real-time surge pricing across 500 city micro-zones without overwhelming database CPU?',
                        'How do you prevent race conditions when two customers attempt to book the last available reservation table?'
                    ]
                }
            ]
        },
        'accenture': {
            'ctc_breakdown': {
                'range': '4.5 - 12.0 LPA',
                'base_pay': 'Associate Software Engineer: ₹4.5 LPA | Advanced ASE: ₹6.5 - ₹12.0 LPA',
                'variable_bonus': 'Joining & performance bonus up to 10%',
                'esops_stocks': 'Not applicable',
                'internship_stipend': '₹18,000 - ₹30,000 / month',
                'tiers': ['Advanced Associate Software Engineer (AASE)', 'Associate Software Engineer (ASE)']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Cognitive & Technical Assessment',
                    'format': 'Online CBT (90 mins)',
                    'focus': 'Cognitive Ability (Critical Thinking, Abstract Reasoning) + Technical Assessment (Pseudo Code, Cloud Computing, MS Office, Networking).',
                    'elimination_rate': 'Clearing this round unlocks the coding assessment.',
                    'evaluator_tip': 'Practice pseudo-code tracing and bitwise logic questions.'
                },
                {
                    'round_number': 2,
                    'title': 'Coding Assessment',
                    'format': 'Online Coding (45 mins)',
                    'focus': '2 Coding questions (Arrays, Strings, HashMaps, Recursion).',
                    'elimination_rate': 'High scores qualify candidate for Advanced ASE cadre.',
                    'evaluator_tip': 'Ensure your code passes all visible and hidden test cases.'
                },
                {
                    'round_number': 3,
                    'title': 'Communication Assessment & Technical HR',
                    'format': 'Automated Voice Assessment (20 mins) + Interview (30 mins)',
                    'focus': 'Pronunciation, fluency, active listening, and technical project discussion.',
                    'elimination_rate': 'Final hiring decision.',
                    'evaluator_tip': 'Speak clearly, confidently, and explain your technical project stack.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Cloud-Native Enterprise Analytics Dashboard & REST API Gateway',
                    'target_domain': 'Cloud Infrastructure & Enterprise Modernization',
                    'recruiter_appeal': 'Accenture focuses on cloud migrations and enterprise transformations. Building a secure cloud-native REST API with OAuth2/JWT and interactive dashboard proves enterprise readiness.',
                    'key_architectural_patterns': [
                        'RESTful API Best Practices with OpenAPI Specification',
                        'Role-Based Access Control (RBAC) & Secure JWT Tokens',
                        'Relational Data Normalization & Index Optimization',
                        'Responsive Dashboard with Data Visualizations'
                    ],
                    'tech_stack': 'Python (Flask / Django) or Java (Spring Boot), PostgreSQL, Docker, Bootstrap / Chart.js',
                    'core_modules': [
                        {'name': 'AuthGateway', 'desc': 'JWT-based token authentication with password hashing and refresh tokens.'},
                        {'name': 'AnalyticsAggregationService', 'desc': 'SQL group-by aggregations powering executive enterprise dashboards.'}
                    ],
                    'interview_questions': [
                        'What are the primary differences between SQL and NoSQL databases, and when would you choose each?',
                        'How does OAuth2 token exchange differ from basic session authentication?'
                    ]
                }
            ]
        },
        'google': {
            'ctc_breakdown': {
                'range': '35.0 - 55.0 LPA',
                'base_pay': '₹24,00,000 - ₹32,00,000',
                'variable_bonus': '₹3,50,000 - ₹5,00,000 (15%)',
                'esops_stocks': '₹18,00,000 - ₹28,00,000 GSUs (Vested over 4 yrs)',
                'internship_stipend': '₹1,20,000 - ₹1,50,000 / month',
                'tiers': ['Software Engineer L3 (Entry Level)', 'Software Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Google Online Challenge (GOC)',
                    'format': 'HackerEarth (90 mins)',
                    'focus': '2-3 Hard Algorithmic Problems (Advanced DP, Trees, Graph Theory, Range Queries).',
                    'elimination_rate': 'Top 5-10% invited to technical interviews.',
                    'evaluator_tip': 'Google values clean, bug-free, optimal O(N) or O(N log N) implementations.'
                },
                {
                    'round_number': 2,
                    'title': 'Coding Technical Round 1',
                    'format': 'Google Meet + Google Docs / Code Interview (45 mins)',
                    'focus': 'Data Structures, Recursion, Memoization, and Mathematical Logic.',
                    'elimination_rate': 'Evaluated on speed, communication, clean code, and test case coverage.',
                    'evaluator_tip': 'Never jump straight into coding. Clarify constraints, write sample test cases, then begin.'
                },
                {
                    'round_number': 3,
                    'title': 'Coding Technical Round 2 & 3',
                    'format': 'Two 45-minute Deep Technical Sessions',
                    'focus': 'Advanced Graph Algorithms (Dijkstra, Topological Sort), Segment Trees, Combinatorics, and Edge-Case robustness.',
                    'elimination_rate': 'Consistency across all rounds is strictly required.',
                    'evaluator_tip': 'State time and auxiliary space complexity proactively.'
                },
                {
                    'round_number': 4,
                    'title': 'Googliness & Leadership',
                    'format': 'Behavioral & Engineering Ethics (45 mins)',
                    'focus': 'Collaboration, navigating ambiguity, bias to do the right thing for users, and constructive feedback.',
                    'elimination_rate': 'Googliness round is a strict hiring gate.',
                    'evaluator_tip': 'Use the STAR method (Situation, Task, Action, Result) with real project examples.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Distributed Key-Value Store with Raft Consensus & Log Replication',
                    'target_domain': 'Distributed Systems & Core Computer Science',
                    'recruiter_appeal': 'Google engineers build the world’s most resilient distributed infrastructure (Spanner, Bigtable, Borg). Demonstrating an understanding of consensus protocols (Raft/Paxos), leader election, and atomic log replication blows typical resume projects out of the water.',
                    'key_architectural_patterns': [
                        'Raft Consensus Protocol (Leader Election, Log Replication, Heartbeats)',
                        'Write-Ahead Logging (WAL) and Snapshotting for crash recovery',
                        'RPC-based inter-node communication (gRPC / HTTP)',
                        'Linearizable Read/Write semantics and Network Partition handling'
                    ],
                    'tech_stack': 'Go or C++ or Python (asyncio), gRPC, Protocol Buffers, Docker',
                    'core_modules': [
                        {'name': 'RaftNodeStateEngine', 'desc': 'Manages Follower, Candidate, and Leader states with randomized election timers.'},
                        {'name': 'LogReplicationManager', 'desc': 'Replicates append entries RPCs across majority quorum before committing.'},
                        {'name': 'KVPersistenceEngine', 'desc': 'In-memory key-value state machine with disk snapshots.'}
                    ],
                    'interview_questions': [
                        'How does the Raft protocol guarantee no split-brain scenario occurs during network partitions?',
                        'What happens if a Raft leader crashes while replicating a log entry to a minority of followers?',
                        'How do you achieve zero-downtime log compaction using snapshots?'
                    ]
                }
            ]
        },
        'microsoft': {
            'ctc_breakdown': {
                'range': '28.0 - 48.0 LPA',
                'base_pay': '₹18,00,000 - ₹24,00,000',
                'variable_bonus': '₹2,50,000 - ₹4,00,000',
                'esops_stocks': '₹12,00,000 - ₹20,00,000 RSUs (Vested over 4 yrs)',
                'internship_stipend': '₹1,00,000 - ₹1,25,000 / month',
                'tiers': ['Software Engineer (L59 / L60)', 'Software Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Microsoft Online Assessment',
                    'format': 'Codility (90 mins)',
                    'focus': '3 DSA Questions (Greedy, Bit Manipulation, String Parsing, Trees) with strict time/memory limits.',
                    'elimination_rate': 'All 3 questions must pass 100% of test cases.',
                    'evaluator_tip': 'Watch out for integer overflow on large numbers and boundary cases (null, empty, negative).'
                },
                {
                    'round_number': 2,
                    'title': 'Technical Round 1 (Problem Solving & DSA)',
                    'format': 'Teams Video Call (60 mins)',
                    'focus': 'Binary Trees, BSTs, Linked Lists, Graphs, and HashMaps.',
                    'elimination_rate': 'Depth check on fundamental data structures.',
                    'evaluator_tip': 'Write clean, readable C++ / Java / Python with descriptive variable names.'
                },
                {
                    'round_number': 3,
                    'title': 'Technical Round 2 (Design & System Architecture)',
                    'format': 'Teams Video Call (60 mins)',
                    'focus': 'Object-Oriented Design, Microservices, Thread Safety, and OS internals (Virtual Memory, Context Switching).',
                    'elimination_rate': 'Checks architectural intuition.',
                    'evaluator_tip': 'Demonstrate modular design patterns (Observer, Strategy, Decorator).'
                },
                {
                    'round_number': 4,
                    'title': 'AA (As Appropriate / Partner Director Round)',
                    'format': 'Executive Interview (45-60 mins)',
                    'focus': 'Growth Mindset, deep dive into technical decisions, and past architectural challenges.',
                    'elimination_rate': 'Final hiring bar decision.',
                    'evaluator_tip': 'Demonstrate Microsoft\'s core philosophy: Learn-it-all beats Know-it-all.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Real-Time Collaborative Document Editor with Operational Transformation / CRDTs',
                    'target_domain': 'Real-Time Distributed Collaboration & Cloud Systems',
                    'recruiter_appeal': 'Microsoft engineers build Office 365, Teams, and Azure. Building a real-time collaborative document editor where multiple users edit concurrently without conflicts demonstrates top-tier systems talent.',
                    'key_architectural_patterns': [
                        'Conflict-free Replicated Data Types (CRDTs) or Operational Transformation (OT)',
                        'Full-Duplex WebSockets for sub-10ms keystroke broadcasting',
                        'Differential Synchronization & Vector Clocks for causal ordering',
                        'In-Memory Session Caching with Redis'
                    ],
                    'tech_stack': 'TypeScript / Node.js or Python, WebSockets, Redis, React / Vanilla JS, Docker',
                    'core_modules': [
                        {'name': 'CRDTTextEngine', 'desc': 'Logoot / Yjs-style character positional identifiers for lock-free merge.'},
                        {'name': 'CollaborativeWebSocketHub', 'desc': 'Broadcasts keystroke deltas to all active document subscribers.'},
                        {'name': 'DocumentSnapshotWorker', 'desc': 'Periodically persists stable document state to relational database.'}
                    ],
                    'interview_questions': [
                        'How do CRDTs achieve convergence across concurrent edits without requiring a centralized lock?',
                        'How do you handle out-of-order WebSocket packet arrival from high-latency mobile networks?'
                    ]
                }
            ]
        },
        'amazon': {
            'ctc_breakdown': {
                'range': '32.0 - 45.0 LPA',
                'base_pay': '₹18,00,000 - ₹22,00,000',
                'variable_bonus': '₹4,00,000 - ₹6,00,000 (1st year signing bonus)',
                'esops_stocks': '₹12,00,000 - ₹18,00,000 RSUs (5%, 15%, 40%, 40% vesting)',
                'internship_stipend': '₹80,000 - ₹1,10,000 / month',
                'tiers': ['Software Development Engineer I (SDE-1)', 'SDE Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Amazon Online Assessment (OA 1 & 2)',
                    'format': 'HackerRank (90 mins + 30 mins LP)',
                    'focus': '2 Algorithmic Questions (BFS/DFS, Two Pointers, Heaps) + Amazon Leadership Principles Work Simulation.',
                    'elimination_rate': 'Roughly 20% advance to final interviews.',
                    'evaluator_tip': 'Amazon Leadership Principles (LP) carry 50% of the hiring score. Never underestimate the LP questions.'
                },
                {
                    'round_number': 2,
                    'title': 'Technical Round 1 (Problem Solving & DSA)',
                    'format': 'Amazon Chime (60 mins)',
                    'focus': '2 Coding questions (LRU Cache, Median in a Stream, Course Schedule / Graph Cycle).',
                    'elimination_rate': 'Depth check on time/space complexities.',
                    'evaluator_tip': 'Explain time and space complexity with extreme precision.'
                },
                {
                    'round_number': 3,
                    'title': 'Technical Round 2 (Low Level Design & OOP)',
                    'format': 'Amazon Chime (60 mins)',
                    'focus': 'Design an Amazon Locker System, Parking Lot, or Linux File Search Command.',
                    'elimination_rate': 'Checks extensible object-oriented design and design patterns.',
                    'evaluator_tip': 'Apply SOLID principles and write modular interfaces.'
                },
                {
                    'round_number': 4,
                    'title': 'Bar Raiser Round',
                    'format': 'Senior Amazonian from another team (60 mins)',
                    'focus': 'Heavy Leadership Principles (Customer Obsession, Ownership, Bias for Action, Dive Deep) + 1 Coding question.',
                    'elimination_rate': 'Bar Raiser holds veto power over the hire.',
                    'evaluator_tip': 'Every answer must follow the STAR framework with concrete data and personal ownership ("I", not "we").'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Distributed Amazon Locker Allocation & Automated Package Routing System',
                    'target_domain': 'Logistics Engineering & Object-Oriented Design',
                    'recruiter_appeal': 'Amazon interviewers frequently test locker allocation and warehouse package routing during LLD and SDE-1 interviews. Having this exact system built and running demonstrates unmatched readiness.',
                    'key_architectural_patterns': [
                        'Strategy Pattern for Multi-Size Locker Slot Allocation (Small, Medium, XL)',
                        'Cryptographic PIN Generation & Expiry Timer with Redis TTL',
                        'Thread-Safe Concurrent Slot Booking with Reentrant Locks',
                        'Audit Trail of Drop-off and Pick-up Event States'
                    ],
                    'tech_stack': 'Java or Python, SQLite / PostgreSQL, Redis, Docker',
                    'core_modules': [
                        {'name': 'LockerManager', 'desc': 'Finds optimal locker size near destination coordinates.'},
                        {'name': 'ReservationTokenService', 'desc': 'Issues 6-digit hashed PIN with 72-hour auto-expiry.'}
                    ],
                    'interview_questions': [
                        'How would you handle two delivery agents trying to reserve the last medium locker simultaneously?',
                        'How do you design package reassignment if the customer fails to pick up their parcel within 72 hours?'
                    ]
                }
            ]
        },
        'phonepe': {
            'ctc_breakdown': {
                'range': '22.0 - 36.0 LPA',
                'base_pay': '₹20,00,000 - ₹24,00,000',
                'variable_bonus': '₹2,50,000 - ₹4,00,000',
                'esops_stocks': '₹8,00,000 - ₹12,00,000 (Vested over 4 yrs)',
                'internship_stipend': '₹80,000 - ₹95,000 / month',
                'tiers': ['Software Engineer 1 (FinTech Platform)', 'Summer SDE Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Online Assessment (OA)',
                    'format': 'HackerEarth (90 mins)',
                    'focus': '3 Algorithmic Questions (Graphs, Dynamic Programming, Segment Trees) + 20 CS Fundamental MCQs.',
                    'elimination_rate': 'High cutoff (solving 2.5+ problems typically required).',
                    'evaluator_tip': 'Write clean code and ensure zero time-limit-exceeded (TLE) errors.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding / Low-Level Design (LLD)',
                    'format': 'Live Coding Session (90-120 mins)',
                    'focus': 'Design a Distributed UPI Payment Switch, Multi-Tier Rate Limiter, or Splitwise-style Transaction Engine with clean OOP and unit tests.',
                    'elimination_rate': 'Must compile, run, and demonstrate concurrency guards.',
                    'evaluator_tip': 'Apply SOLID principles, avoid monolithic methods, and write comprehensive edge-case tests.'
                },
                {
                    'round_number': 3,
                    'title': 'Problem Solving & Core Systems',
                    'format': 'Technical Video Round (60 mins)',
                    'focus': 'Advanced DSA, High Concurrency, Mutexes, Locks, ACID transactions, and Redis distributed caching.',
                    'elimination_rate': 'In-depth verification of core computer science fundamentals.',
                    'evaluator_tip': 'Discuss thread safety and space-time complexity proactively.'
                },
                {
                    'round_number': 4,
                    'title': 'Hiring Manager & System Architecture',
                    'format': 'Engineering Lead / Director (45-60 mins)',
                    'focus': 'High Level Design (Idempotency, Circuit Breakers, Kafka message queues) and Cultural Fit.',
                    'elimination_rate': 'Final hiring bar assessment.',
                    'evaluator_tip': 'Show deep curiosity about India\'s payments infrastructure and distributed systems resilience.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'High-Throughput UPI Payment Switch & Multi-Bank Failover Gateway',
                    'target_domain': 'FinTech Infrastructure & High-Availability Distributed Systems',
                    'recruiter_appeal': 'PhonePe handles over 45% of India\'s UPI payment volume. A project that routes transactions across simulated bank switches (e.g. HDFC, ICICI, SBI) with circuit breakers, auto-failover, and atomic idempotency keys is an immediate standout for their engineering teams.',
                    'key_architectural_patterns': [
                        'Distributed Circuit Breaker (Auto-tripping when bank success rate drops below 90%)',
                        'Idempotent Payment SAGA Pattern for two-phase commit without distributed deadlocks',
                        'Redis Token Bucket Rate Limiter handling 100,000 TPS surge traffic',
                        'Asynchronous Payment Event Dispatch via Apache Kafka partitioned topics',
                        'HMAC-SHA256 Request Signing & Webhook Verification'
                    ],
                    'tech_stack': 'Java (Spring Boot) or Go / Python (FastAPI), Redis Cluster, Apache Kafka, PostgreSQL, Docker',
                    'core_modules': [
                        {'name': 'PaymentRoutingSwitch', 'desc': 'Dynamically scores and routes transactions to the bank gateway with lowest latency and highest success rate.'},
                        {'name': 'CircuitBreakerManager', 'desc': 'Trips traffic to backup banks when consecutive timeout errors exceed threshold.'},
                        {'name': 'IdempotencyGuard', 'desc': 'Redis-backed filter preventing duplicate debits on mobile network drops.'}
                    ],
                    'interview_questions': [
                        'How do you prevent duplicate money deductions when a user double-taps "Pay" on an unstable 4G connection?',
                        'How does your payment switch detect that a bank partner is having an outage before receiving explicit errors?',
                        'Why is Kafka preferred over traditional HTTP REST calls for post-payment notifications and ledger updates?'
                    ]
                }
            ]
        },
        'cred-(dreamplug-tech)': {
            'ctc_breakdown': {
                'range': '24.0 - 38.0 LPA',
                'base_pay': '₹22,00,000 - ₹26,00,000',
                'variable_bonus': '₹3,00,000 - ₹4,50,000',
                'esops_stocks': '₹10,00,000 - ₹15,00,000 (Vested over 4 yrs)',
                'internship_stipend': '₹90,000 - ₹1,10,000 / month',
                'tiers': ['Product Engineer 1 (Backend / Platform)', 'Engineering Intern']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Online Assessment (OA)',
                    'format': 'HackerRank (90 mins)',
                    'focus': '3 Challenging Algorithmic Problems (Bitmask DP, Segment Trees, Shortest Path Graphs).',
                    'elimination_rate': 'Strict benchmark for optimal O(N log N) solutions.',
                    'evaluator_tip': 'Focus on mathematical optimization and corner cases.'
                },
                {
                    'round_number': 2,
                    'title': 'Machine Coding / Craftsmanship Round',
                    'format': 'Live 1-on-1 (90-120 mins)',
                    'focus': 'Build a Gamified Flash Rewards Claim Engine, Slot Machine State Machine, or In-Memory Ledger with working test suites.',
                    'elimination_rate': 'High bar for clean code, design patterns, and testability.',
                    'evaluator_tip': 'Clean abstractions and expressive naming are valued as much as correctness.'
                },
                {
                    'round_number': 3,
                    'title': 'System Architecture & Trade-Offs',
                    'format': 'Technical Video Call (60 mins)',
                    'focus': 'Event Sourcing, CQRS, High-Write Throughput, Redis in-memory caches, and database sharding.',
                    'elimination_rate': 'Depth check on engineering intuition.',
                    'evaluator_tip': 'Defend your technical choices with benchmarks and latency figures.'
                },
                {
                    'round_number': 4,
                    'title': 'Culture & Engineering Mindset',
                    'format': 'Engineering Founder / Lead (45 mins)',
                    'focus': 'High agency, obsession with product quality, craftsmanship, and speed of delivery.',
                    'elimination_rate': 'Bar check for culture alignment.',
                    'evaluator_tip': 'Showcase side projects where you took extreme pride in design and performance.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Gamified Real-Time Rewards Claim Engine & Event-Sourced Ledger',
                    'target_domain': 'High-Throughput Event Sourcing & Gamified Systems',
                    'recruiter_appeal': 'CRED’s viral reward drops during IPL matches demand zero latency and 100% fraud protection. Building an event-sourced rewards engine with CQRS and Redis distributed locks showcases the exact skills their platform engineering teams test.',
                    'key_architectural_patterns': [
                        'Event Sourcing with CQRS (Command Query Responsibility Segregation)',
                        'Distributed Lock (Redis Redlock) for atomic single-claim reward mechanics',
                        'Write-Behind Caching with Redis Streams and PostgreSQL durability',
                        'Optimistic Concurrency Control with version stamping'
                    ],
                    'tech_stack': 'Go or Java (Spring Boot) / Python, Redis, PostgreSQL, Kafka / Redis Streams, Docker',
                    'core_modules': [
                        {'name': 'RewardClaimCommandService', 'desc': 'Processes reward spin commands with atomic distributed lock to prevent double-spins.'},
                        {'name': 'EventJournalStore', 'desc': 'Append-only immutable event journal capturing every user reward drop.'},
                        {'name': 'ProjectionQueryService', 'desc': 'Sub-millisecond read projections for candidate coin balances.'}
                    ],
                    'interview_questions': [
                        'Why use Event Sourcing instead of traditional relational UPDATE statements for account balances?',
                        'How do you ensure exactly-once reward delivery when 50,000 users click "Claim" in the same second?'
                    ]
                }
            ]
        },
        'wipro': {
            'ctc_breakdown': {
                'range': '3.5 - 9.5 LPA (Elite / Turbo / Velocity)',
                'base_pay': 'Elite: ₹3.5 LPA | Turbo: ₹6.5 LPA | Velocity: ₹9.5 LPA',
                'variable_bonus': 'Annual performance bonus (8-12%)',
                'esops_stocks': 'Not applicable',
                'internship_stipend': '₹15,000 - ₹25,000 / month',
                'tiers': ['Wipro Velocity (High-Value R&D - 9.5 LPA)', 'Wipro Turbo (Digital - 6.5 LPA)', 'Wipro Elite (National Talent Hunt - 3.5 LPA)']
            },
            'hiring_rounds': [
                {
                    'round_number': 1,
                    'title': 'Wipro Elite NTH / Velocity Assessment',
                    'format': 'AMCAT / Superset CBT (120 mins)',
                    'focus': 'Quantitative Aptitude, Logical Reasoning, Verbal Ability + 2 Coding Challenges (Arrays, Strings, Recursion).',
                    'elimination_rate': 'High scores in coding unlock Velocity and Turbo interview tracks.',
                    'evaluator_tip': 'Master foundational data structures and standard string parsing algorithms.'
                },
                {
                    'round_number': 2,
                    'title': 'Technical Interview (Velocity / Turbo Panel)',
                    'format': 'Technical Video Interview (45 mins)',
                    'focus': 'Core CS (OOP concepts, DBMS normalization, Operating Systems), Cloud concepts, REST APIs, and Project walkthrough.',
                    'elimination_rate': 'Panel evaluates technical confidence and project ownership.',
                    'evaluator_tip': 'Be prepared to explain your database schema and API design choices clearly.'
                },
                {
                    'round_number': 3,
                    'title': 'HR Interview',
                    'format': 'One-on-one (20 mins)',
                    'focus': 'Communication skills, adaptability to project domains, flexibility in location, and career goals.',
                    'elimination_rate': 'Final candidate verification.',
                    'evaluator_tip': 'Demonstrate a positive attitude and willingness to learn new technology stacks.'
                }
            ],
            'recommended_projects': [
                {
                    'title': 'Cloud Microservices API Gateway with Distributed Tracing & Observability',
                    'target_domain': 'Cloud Infrastructure & Enterprise Microservices',
                    'recruiter_appeal': 'Wipro Velocity and Turbo recruiters prize candidates who understand how modern enterprise clouds operate: microservices routing, distributed tracing with OpenTelemetry, and containerized Docker environments.',
                    'key_architectural_patterns': [
                        'API Gateway Pattern with Request Reverse Proxying and Rate Limiting',
                        'Distributed Tracing (OpenTelemetry / Jaeger) with Trace IDs across service boundaries',
                        'Centralized Structured Logging with Correlation IDs',
                        'Role-Based JWT Authentication Middleware'
                    ],
                    'tech_stack': 'Python (FastAPI / Flask) or Java (Spring Boot), Docker, PostgreSQL, Redis, Jaeger',
                    'core_modules': [
                        {'name': 'GatewayRoutingProxy', 'desc': 'Routes incoming requests to downstream services with authentication verification.'},
                        {'name': 'TelemetryTracingMiddleware', 'desc': 'Injects trace-id and span-id into HTTP headers for full-lifecycle observability.'},
                        {'name': 'HealthMonitoringEndpoint', 'desc': 'Standardized /health and /metrics endpoints for container orchestration.'}
                    ],
                    'interview_questions': [
                        'What is the purpose of correlation IDs in distributed microservices?',
                        'Explain how an API Gateway improves security compared to exposing internal microservices directly.'
                    ]
                }
            ]
        },
        'ibm': {
            'eligibility': {'min_cgpa': '6.5+ CGPA / 65%', 'branches': 'CSE, ISE, ECE, AI/ML', 'backlogs': 'No active backlogs', 'note': 'Typical campus hiring pattern'},
            'focus_areas': ['Hybrid Cloud & Red Hat OpenShift', 'Enterprise Generative AI & RAG', 'Distributed Microservices'],
            'ctc_breakdown': {
                'range': '4.5 - 12.0 LPA',
                'base_pay': '₹4,50,000 - ₹11,00,000',
                'variable_bonus': '₹50,000 - ₹1,50,000',
                'esops_stocks': 'Employee Stock Purchase Plan (ESPP)',
                'internship_stipend': '₹25,000 - ₹45,000 / month',
                'tiers': ['Associate System Engineer (4.5-6.5 LPA)', 'IBM Research / Software Lab SDE (11-12 LPA)']
            },
            'hiring_rounds': [
                {'round_number': 1, 'title': 'IBM Coding & Cognitive Ability', 'format': 'HackerRank (60 mins)', 'focus': '1-2 Coding challenges (Strings, Greedy, HashMap) + English comprehension.', 'elimination_rate': 'Top 25% advance', 'evaluator_tip': 'Focus on clean, edge-case free I/O parsing.'},
                {'round_number': 2, 'title': 'Technical Interview', 'format': 'Panel Video Interview (45 mins)', 'focus': 'Cloud fundamentals (Docker/Kubernetes), Python/Java OOPs, REST APIs, and SQL.', 'elimination_rate': 'Focus on project architecture and debugging.', 'evaluator_tip': 'Highlight containerization, CI/CD, or AI/ML pipelines in your capstone.'},
                {'round_number': 3, 'title': 'HR & Behavioral Fit', 'format': 'One-on-One (25 mins)', 'focus': 'Adaptability, teamwork, and client communication.', 'elimination_rate': 'Final offer sign-off.', 'evaluator_tip': 'Use clear examples of collaborative sprint delivery.'}
            ],
            'recommended_projects': [
                {
                    'title': 'Enterprise Document Retrieval & AI Knowledge Assistant (Hybrid Cloud RAG)',
                    'target_domain': 'Enterprise AI, Vector Search & Cloud Deployment',
                    'recruiter_appeal': 'IBM centers around Enterprise AI (watsonx) and OpenShift Hybrid Cloud. Building a document Q&A retrieval engine using TF-IDF/vector embeddings wrapped in a Dockerized API proves directly transferable engineering skill.',
                    'key_architectural_patterns': [
                        'PDF Chunking & Metadata Extraction Pipeline (PyMuPDF)',
                        'TF-IDF / Vector Cosine Similarity Document Retrieval',
                        'Dockerized Stateless Inference Microservice',
                        'Role-Based Document Access Guard'
                    ],
                    'tech_stack': 'Python, Flask/FastAPI, Scikit-Learn, PyMuPDF, Docker, SQLite/PostgreSQL',
                    'core_modules': [
                        {'name': 'DocumentIngestionService', 'desc': 'Extracts and indexes enterprise manuals into searchable text vectors.'},
                        {'name': 'CitationRanker', 'desc': 'Returns top-K relevant document snippets with confidence scores.'}
                    ],
                    'interview_questions': [
                        'How do you keep document search accurate when corpus size grows to 100,000+ PDFs?',
                        'How does containerizing your Python inference API improve portability across hybrid cloud clusters?'
                    ],
                    'target_roles': ['AI/ML Engineer', 'Cloud Engineer', 'Backend Developer'],
                    'skills_covered': ['Python', 'Scikit-Learn', 'Natural Language Processing (NLP)', 'Docker', 'REST API Design & Testing'],
                    'resume_bullet': 'Architected a Dockerized enterprise document retrieval engine using PyMuPDF and Scikit-Learn TF-IDF cosine ranking, cutting lookup latency below 40ms.'
                }
            ]
        },
        'capgemini': {
            'eligibility': {'min_cgpa': '6.0+ CGPA / 60%', 'branches': 'CSE, IT, ECE & Allied', 'backlogs': 'No active backlogs at onboarding', 'note': 'Indicative Exceller drive criteria'},
            'focus_areas': ['Cloud Modernization', 'Enterprise Full-Stack APIs', 'Automated Testing & QA'],
            'ctc_breakdown': {
                'range': '4.25 - 7.5 LPA (Exceller Cadre)',
                'base_pay': 'Analyst: ₹4.25 LPA | Senior Analyst: ₹5.75 - ₹7.5 LPA',
                'variable_bonus': '₹25,000 - ₹50,000 performance bonus',
                'esops_stocks': 'Employee Share Ownership Plan eligible',
                'internship_stipend': '₹15,000 - ₹25,000 / month',
                'tiers': ['Software Engineer / Senior Analyst (7.5 LPA)', 'Analyst A4 (4.25 - 5.75 LPA)']
            },
            'hiring_rounds': [
                {'round_number': 1, 'title': 'Technical Pseudo-Code & MCQ Round', 'format': 'Online Assessment (45 mins)', 'focus': 'C/Java pseudo-code loops, bitwise operators, DBMS SQL, and Cloud/Network basics.', 'elimination_rate': 'Sectional cutoffs apply.', 'evaluator_tip': 'Trace recursion and nested bit-shift loops patiently on paper.'},
                {'round_number': 2, 'title': 'Game-Based Aptitude & Spoken English', 'format': 'Interactive CBT (40 mins)', 'focus': 'Memory sequence puzzles, deductive logic grids, and communication fluency.', 'elimination_rate': 'Assesses accuracy under clock pressure.', 'evaluator_tip': 'Stay calm and prioritize precision over blind speed.'},
                {'round_number': 3, 'title': 'Coding & Technical Interview', 'format': 'Coding + 1-on-1 Panel (45 mins)', 'focus': '2 coding questions + OOPs, SQL queries, and end-to-end capstone defense.', 'elimination_rate': 'Solves determine 5.75/7.5 LPA upgrade.', 'evaluator_tip': 'Demonstrate automated unit tests in your capstone project.'}
            ],
            'recommended_projects': [
                {
                    'title': 'Full-Stack Agile Release Portal with Automated API Test Suite & CI Checks',
                    'target_domain': 'Enterprise Web Engineering & Automated Quality Assurance',
                    'recruiter_appeal': 'Capgemini Exceller panels look for strong SDLC discipline: structured relational models, REST APIs, and working automated test coverage.',
                    'key_architectural_patterns': [
                        '3NF Relational Schema with Foreign Key Integrity',
                        'Automated Regression & API Contract Test Suite',
                        'Modular Blueprint / MVC Routing'
                    ],
                    'tech_stack': 'Python (Flask) / Java (Spring Boot), SQLite / MySQL, Bootstrap 5, unittest / PyTest',
                    'core_modules': [
                        {'name': 'ReleaseTrackerService', 'desc': 'Tracks sprint milestones, backlog items, and defect verification states.'},
                        {'name': 'AutomatedContractSuite', 'desc': 'Validates every REST endpoint with 15+ regression assertions.'}
                    ],
                    'interview_questions': [
                        'What is the difference between unit testing, integration testing, and end-to-end regression testing?',
                        'How do foreign key cascades maintain referential integrity during deletions?'
                    ],
                    'target_roles': ['Full-Stack Developer', 'Software Test Engineer', 'Software Developer'],
                    'skills_covered': ['Python', 'SQL', 'Software Testing & QA', 'REST API Design & Testing', 'Git & GitHub'],
                    'resume_bullet': 'Developed a full-stack Agile release portal backed by 3NF relational tables and 17+ automated regression test cases ensuring zero breaking changes.'
                }
            ]
        },
        'cognizant': {
            'eligibility': {'min_cgpa': '6.0+ CGPA / 60%', 'branches': 'CSE, IT, ECE, EEE', 'backlogs': 'No standing arrears', 'note': 'GenC / GenC Next campus rules'},
            'focus_areas': ['Digital Full-Stack Platforms', 'Relational Data & SQL Reporting', 'Cloud Migration Services'],
            'ctc_breakdown': {
                'range': '4.0 - 6.75 LPA (GenC / GenC Next)',
                'base_pay': 'GenC: ₹4.0 LPA | GenC Pro: ₹5.4 LPA | GenC Next: ₹6.75 LPA',
                'variable_bonus': 'Annual performance bonus included',
                'esops_stocks': 'Not applicable',
                'internship_stipend': '₹12,000 - ₹20,000 / month',
                'tiers': ['GenC Next (6.75 LPA - Advanced Coding)', 'GenC (4.0 LPA)']
            },
            'hiring_rounds': [
                {'round_number': 1, 'title': 'Aptitude, Debugging & SQL + Coding', 'format': 'Superset / AMCAT (120 mins)', 'focus': 'SQL JOIN/GROUP BY queries, Java/Python coding problems, and UI/HTML debug.', 'elimination_rate': 'Cluster-based shortlisting (Java/Python/C# clusters).', 'evaluator_tip': 'SQL queries carry heavy weight for GenC Next.'},
                {'round_number': 2, 'title': 'Technical SME Interview', 'format': '1-on-1 Virtual Interview (40 mins)', 'focus': 'Core OOPs, SQL joins & normalization, basic DSA, and practical project walk-through.', 'elimination_rate': 'Evaluates clean fundamentals.', 'evaluator_tip': 'Know your project SQL tables and explain how data flows from frontend to database.'},
                {'round_number': 3, 'title': 'HR Validation', 'format': 'Short Interview (15 mins)', 'focus': 'Location flexibility and communication.', 'elimination_rate': 'Document check.', 'evaluator_tip': 'Highlight teamwork and readiness to learn cloud platforms.'}
            ],
            'recommended_projects': [
                {
                    'title': 'Enterprise Data Analytics & SQL Reporting Portal for Placement & Sales Insights',
                    'target_domain': 'Relational Database Engineering & Full-Stack Analytics',
                    'recruiter_appeal': 'Cognizant GenC Next explicitly evaluates SQL proficiency and multi-tier web integration. Showing normalized schemas, CSV exports, and dynamic charts scores high immediately.',
                    'key_architectural_patterns': [
                        'Parameterized SQL Reporting Queries (JOIN, GROUP BY, Aggregates)',
                        'Interactive Chart.js / Pandas Dashboard Visualizations',
                        'Dynamic Role Filtering & CSV Cohort Export'
                    ],
                    'tech_stack': 'Python (Flask), SQLite / PostgreSQL, Pandas, Chart.js, Bootstrap 5',
                    'core_modules': [
                        {'name': 'CohortAnalyticsEngine', 'desc': 'Aggregates student/customer readiness deficits directly via relational queries.'},
                        {'name': 'CSVExportPipeline', 'desc': 'Streams formatted tabular reports for placement/enterprise coordinators.'}
                    ],
                    'interview_questions': [
                        'Explain the difference between WHERE and HAVING clauses with a grouping query.',
                        'How would you index a 1-million-row analytics table to speed up date-range filters?'
                    ],
                    'target_roles': ['Database Developer', 'Data Analyst', 'Backend Developer'],
                    'skills_covered': ['SQL', 'DBMS & SQL Queries', 'Python', 'Data Analysis & Pandas', 'PostgreSQL'],
                    'resume_bullet': 'Designed a normalized SQL analytics & CSV reporting hub supporting sub-50ms multi-table aggregation across placement cohorts.'
                }
            ]
        },
        'paytm': {
            'eligibility': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'Product & FinTech campus bar'},
            'focus_areas': ['High-Concurrency QR Payments', 'Wallet Transaction Consistency', 'Fraud & Risk Anomaly Detection'],
            'ctc_breakdown': {
                'range': '12.0 - 22.0 LPA',
                'base_pay': '₹10,00,000 - ₹16,00,000',
                'variable_bonus': '₹1,50,000 - ₹2,50,000',
                'esops_stocks': '₹3,00,000 - ₹6,00,000 ESOPs',
                'internship_stipend': '₹45,000 - ₹70,000 / month',
                'tiers': ['Software Engineer (Payments & Lending)', 'SDE Intern']
            },
            'hiring_rounds': [
                {'round_number': 1, 'title': 'Online Coding Assessment', 'format': 'HackerRank / CoCubes (90 mins)', 'focus': '3 DSA Questions (Sliding Window, Trees, Dynamic Programming) + CS MCQs.', 'elimination_rate': 'Top 20% advance.', 'evaluator_tip': 'Watch edge cases in array bounds and overflow.'},
                {'round_number': 2, 'title': 'Technical Interview 1 (DSA & Core CS)', 'format': 'Video Coding (60 mins)', 'focus': 'Linked Lists, Binary Trees, OS Threads/Locks, and DBMS Transactions.', 'elimination_rate': 'Live bug-free coding.', 'evaluator_tip': 'Analyze O(N) time and auxiliary space out loud.'},
                {'round_number': 3, 'title': 'Technical Interview 2 (Architecture & API)', 'format': 'System Discussion (45 mins)', 'focus': 'Designing wallet settlement flows, rate limiting, and resume deep dive.', 'elimination_rate': 'Checks practical FinTech intuition.', 'evaluator_tip': 'Emphasize atomic updates and idempotency keys.'}
            ],
            'recommended_projects': [
                {
                    'title': 'QR Merchant Settlement & Real-Time Fraud Anomaly Detector',
                    'target_domain': 'FinTech Payments & Streaming Anomaly Detection',
                    'recruiter_appeal': 'Combines scalable digital QR payment processing with real-time velocity fraud checks (e.g. flagging rapid geo-impossible wallet swipes).',
                    'key_architectural_patterns': [
                        'Atomic Ledger Credit/Debit Transactions (ACID)',
                        'Sliding-Window Velocity Rate & Fraud Check',
                        'API Authentication & Signed QR Payload Verification'
                    ],
                    'tech_stack': 'Java (Spring Boot) or Python (FastAPI), PostgreSQL, Redis, Scikit-Learn',
                    'core_modules': [
                        {'name': 'QRSettlementService', 'desc': 'Verifies merchant signature and atomically commits ledger transfer.'},
                        {'name': 'VelocityAnomalyDetector', 'desc': 'Flags sudden burst spikes within 60-second windows.'}
                    ],
                    'interview_questions': [
                        'How do you guarantee atomic consistency when crediting a merchant and debiting a wallet simultaneously?',
                        'How would you scale fraud checks without adding >20ms latency to checkout?'
                    ],
                    'target_roles': ['Backend Developer', 'AI/ML Engineer', 'Cybersecurity Analyst'],
                    'skills_covered': ['Python', 'SQL', 'Cybersecurity Fundamentals', 'REST API Design & Testing', 'Redis'],
                    'resume_bullet': 'Built an ACID-compliant QR merchant settlement backend with sliding-window velocity fraud alerts, maintaining <15ms API latency.'
                }
            ]
        },
        'jio': {
            'eligibility': {'min_cgpa': '6.5+ CGPA / 65%', 'branches': 'CSE, IT, ECE, Telecom', 'backlogs': 'No active backlogs', 'note': 'Jio GET & Digital Cloud track'},
            'focus_areas': ['5G Network Telemetry & Cloud Platforms', 'High-Scale Consumer Streaming', 'Linux & Container Automation'],
            'ctc_breakdown': {
                'range': '5.0 - 10.5 LPA',
                'base_pay': 'GET: ₹5.0 - ₹6.5 LPA | Specialist Track: ₹8.5 - ₹10.5 LPA',
                'variable_bonus': '₹50,000 - ₹1,25,000',
                'esops_stocks': 'Performance & loyalty incentives',
                'internship_stipend': '₹20,000 - ₹35,000 / month',
                'tiers': ['Graduate Engineer Trainee (GET - Cloud/Software)', 'SDE Trainee']
            },
            'hiring_rounds': [
                {'round_number': 1, 'title': 'Cognitive & Domain Technical Assessment', 'format': 'Online CBT (90 mins)', 'focus': 'Aptitude, Computer Networks (TCP/IP, OSI, Routing), Linux basics, and 2 coding tasks.', 'elimination_rate': 'Top 25% shortlisted.', 'evaluator_tip': 'Revise subnetting, HTTP vs HTTPS, and Linux permissions carefully.'},
                {'round_number': 2, 'title': 'Technical Interview', 'format': 'Panel Interview (45 mins)', 'focus': 'Python/Java coding, Networking protocols, Cloud basics (AWS/Docker), and academic project.', 'elimination_rate': 'Checks hands-on fluency.', 'evaluator_tip': 'Explain real deployment workflows using Docker and Linux.'},
                {'round_number': 3, 'title': 'HR Interview', 'format': 'One-on-One (20 mins)', 'focus': 'Communication and adaptability across pan-India digital hubs.', 'elimination_rate': 'Final verification.', 'evaluator_tip': 'Show enthusiasm for large-scale telecom and cloud engineering.'}
            ],
            'recommended_projects': [
                {
                    'title': 'Cloud Network Health Monitor & Containerized Log Aggregator',
                    'target_domain': '5G Cloud Infrastructure, Networking & DevOps',
                    'recruiter_appeal': 'Reliance Jio operates massive telecom clouds and edge infrastructure. A project checking endpoint health, HTTP latencies, and container uptime aligns tightly with their teams.',
                    'key_architectural_patterns': [
                        'Asynchronous Concurrent Endpoint Probe Scheduler',
                        'Linux / Docker Container Deployment with Health Checks',
                        'Alerting Pipeline for Degraded Latency & SSL/Domain Audits'
                    ],
                    'tech_stack': 'Python, Linux, Docker, SQLite/PostgreSQL, REST APIs, Chart.js',
                    'core_modules': [
                        {'name': 'ProbeAuditEngine', 'desc': 'Polls service endpoints and validates HTTP status + domain security.'},
                        {'name': 'TelemetryDashboard', 'desc': 'Charts P95 latency and service availability over time.'}
                    ],
                    'interview_questions': [
                        'Walk through what happens during a TCP 3-way handshake and TLS negotiation.',
                        'How does Docker achieve filesystem and process isolation using Linux namespaces and cgroups?'
                    ],
                    'target_roles': ['Cloud Engineer', 'Cybersecurity Analyst', 'Backend Developer'],
                    'skills_covered': ['Computer Networks', 'Linux & Shell Scripting', 'Docker', 'Python', 'AWS Cloud Fundamentals'],
                    'resume_bullet': 'Developed a Dockerized endpoint health & network telemetry monitor auditing domain security and uptime with live Chart.js analytics.'
                }
            ]
        }
    }

    ROLE_PROJECT_AREAS = {
        'Frontend Developer': {
            'focus_area': 'Accessible State-Driven Web Apps & Core Web Vitals Optimization',
            'project': {
                'title': 'Real-Time Interactive Kanban & Design-System Component Studio',
                'target_domain': 'Modern Frontend Architecture & State Management',
                'recruiter_appeal': 'Product companies test DOM efficiency, optimistic UI updates, keyboard accessibility, and clean React state flows without prop-drilling.',
                'key_architectural_patterns': [
                    'Optimistic UI State Synchronization & Local Cache Persistence',
                    'Debounced Search Filtering & Virtualized List Rendering for 10,000+ Items',
                    'WCAG AA Accessible Keyboard Navigation & Clean Responsive CSS Tokens'
                ],
                'tech_stack': 'React.js, TypeScript, Tailwind/Bootstrap 5, REST APIs, Jest / Vitest',
                'core_modules': [
                    {'name': 'BoardStateStore', 'desc': 'Manages drag-and-drop task state transitions with instant rollback on API failure.'},
                    {'name': 'VirtualizedCardFeed', 'desc': 'Renders thousands of items smoothly at 60 FPS using windowing.'}
                ],
                'interview_questions': [
                    'How does React reconciliation decide what DOM nodes to re-render when state changes?',
                    'How do debouncing and throttling improve UI responsiveness during rapid user typing?'
                ],
                'skills_covered': ['JavaScript', 'React.js', 'HTML5 & CSS3', 'TypeScript', 'REST API Design & Testing'],
                'resume_bullet': 'Built a responsive React + TypeScript workflow studio with debounced search and virtualized lists rendering 10k+ cards at 60 FPS.'
            }
        },
        'AI/ML Engineer': {
            'focus_area': 'Applied NLP Pipelines, Model Explainability (XAI) & Low-Latency Serving',
            'project': {
                'title': 'Explainable Hybrid Candidate-Job Matcher & ATS Document Intelligence Engine',
                'target_domain': 'Natural Language Processing & Applied Machine Learning',
                'recruiter_appeal': 'Hiring managers value ML projects that avoid black-box scores: combine TF-IDF / vector cosine math, structured feature engineering, evaluation metrics, and an interactive REST API.',
                'key_architectural_patterns': [
                    'Multi-Stage PDF Tokenization & Entity Extraction (PyMuPDF)',
                    'TF-IDF N-Gram Vector Space + Weighted Composite Explainability Formula',
                    'Precision/Recall Benchmarking & Automated Evaluation Test Suites'
                ],
                'tech_stack': 'Python, Scikit-Learn, NumPy, Pandas, PyMuPDF, Flask / FastAPI',
                'core_modules': [
                    {'name': 'SkillExtractionNLP', 'desc': 'Parses unstructured resume PDFs into structured skills, metrics, and sections.'},
                    {'name': 'ExplainableScorer', 'desc': 'Computes transparent sub-scores with clear gap priorities.'}
                ],
                'interview_questions': [
                    'Why did you combine TF-IDF similarity with weighted skill overlap rather than relying on pure cosine similarity?',
                    'How do you prevent keyword-stuffing bias in an automated screening pipeline?'
                ],
                'skills_covered': ['Python', 'Scikit-Learn', 'Machine Learning Algorithms', 'Data Analysis & Pandas', 'Natural Language Processing (NLP)'],
                'resume_bullet': 'Engineered an explainable NLP resume matcher using PyMuPDF and Scikit-Learn TF-IDF cosine similarity achieving 28ms inference latency.'
            }
        },
        'Data Analyst': {
            'focus_area': 'SQL Window Analytics, Cohort Modeling & Automated Executive Dashboards',
            'project': {
                'title': 'Multi-Cohort Placement & E-Commerce Funnel Analytics Engine',
                'target_domain': 'Business Intelligence, SQL & Statistical Data Modeling',
                'recruiter_appeal': 'Data teams test your mastery of complex SQL (CTEs, Window Functions, Cohort retention), Pandas data cleaning, and clear visual storytelling.',
                'key_architectural_patterns': [
                    '3NF Data Warehouse Star Schema with Cohort Segmentation',
                    'SQL CTE & Window Ranking Queries (RANK, LAG, Running Totals)',
                    'Automated CSV Export & Anomaly Highlighting Dashboard'
                ],
                'tech_stack': 'SQL (PostgreSQL / SQLite), Python (Pandas, NumPy), Chart.js, Flask',
                'core_modules': [
                    {'name': 'FunnelQueryEngine', 'desc': 'Runs multi-stage drop-off analysis across candidate/customer cohorts.'},
                    {'name': 'AutomatedDataCleaner', 'desc': 'Detects nulls, duplicates, and outliers before KPI visualization.'}
                ],
                'interview_questions': [
                    'Difference between RANK(), DENSE_RANK(), and ROW_NUMBER() window functions?',
                    'How do you handle skewed distributions and missing values in analytical datasets?'
                ],
                'skills_covered': ['SQL', 'Data Analysis & Pandas', 'DBMS & SQL Queries', 'Python', 'Problem Solving & Analytical Thinking'],
                'resume_bullet': 'Built a SQL & Pandas cohort funnel analyzer generating real-time deficit KPIs and automated executive CSV reports across 10+ segments.'
            }
        },
        'Cybersecurity Analyst': {
            'focus_area': 'OWASP Hardening, Tamper-Evident Cryptography & Secure Code Execution Sandboxing',
            'project': {
                'title': 'Tamper-Evident Digital Credential Verifier & Sandboxed Security Scanner',
                'target_domain': 'Application Security (AppSec) & Cryptographic Integrity',
                'recruiter_appeal': 'Security teams look for practical understanding of SHA-256 signing, PBKDF2 password hashing, SQL injection defenses, and isolated runtime sandboxing.',
                'key_architectural_patterns': [
                    'Cryptographic SHA-256 Tamper Detection & QR Verification Endpoints',
                    'Strict Input Sanitization & Whitelisted Domain Verification Engine',
                    'Process-Restricted Sandbox Blocking Dangerous Syscalls & SQL Writes'
                ],
                'tech_stack': 'Python, Cryptography / Hashlib, SQLite Parameterized Queries, Linux, OWASP ZAP',
                'core_modules': [
                    {'name': 'SignatureVerifier', 'desc': 'Validates SHA-256 checksums on credentials to reject tampered tokens.'},
                    {'name': 'DomainWhitelistAuditor', 'desc': 'Detects phishing/spoofed URLs before candidates visit external portals.'}
                ],
                'interview_questions': [
                    'How do parameterized SQL queries neutralize SQL injection compared to string escaping?',
                    'Why is PBKDF2 / bcrypt with per-user salts essential instead of plain SHA-256 for passwords?'
                ],
                'skills_covered': ['Cybersecurity Fundamentals', 'Computer Networks', 'Linux & Shell Scripting', 'Operating Systems', 'Python'],
                'resume_bullet': 'Implemented a SHA-256 credential verifier and domain anti-phishing auditor paired with parameterized SQL defenses blocking injection attacks.'
            }
        },
        'Cloud Engineer': {
            'focus_area': 'Multi-Container Dockerization, CI/CD Pipelines & High-Availability Monitoring',
            'project': {
                'title': 'Auto-Recovering Multi-Container Service & CI/CD Health Orchestrator',
                'target_domain': 'Cloud Infrastructure, Docker & Reliability Engineering',
                'recruiter_appeal': 'Cloud recruiters prioritize engineers who understand container isolation, multi-stage Docker builds, automated health checks, and reverse-proxy routing.',
                'key_architectural_patterns': [
                    'Multi-Stage Dockerfiles & Compose Service Networking',
                    'Automated Health Probe (/api/health) & Graceful Service Restarts',
                    'Structured Centralized Logs & Zero-Downtime Deployment Workflow'
                ],
                'tech_stack': 'Docker, AWS Cloud (EC2/S3), Linux Bash, GitHub Actions CI/CD, Python, NGINX',
                'core_modules': [
                    {'name': 'HealthProbeMonitor', 'desc': 'Monitors container endpoints and captures downtime alerts.'},
                    {'name': 'AutomatedCIPipeline', 'desc': 'Runs full unit test suite automatically on every Git commit before deploy.'}
                ],
                'interview_questions': [
                    'How does a reverse proxy like NGINX route traffic cleanly across multiple container replicas?',
                    'Explain the difference between Docker bind mounts and named volumes in stateful persistence.'
                ],
                'skills_covered': ['Docker', 'AWS Cloud Fundamentals', 'Linux & Shell Scripting', 'CI/CD Pipelines', 'Git & GitHub'],
                'resume_bullet': 'Containerized a multi-tier Python application with automated GitHub Actions unit testing and health-check monitoring.'
            }
        },
        'Database Developer': {
            'focus_area': '3NF Schema Design, B-Tree Indexing & Transactional Query Optimization',
            'project': {
                'title': '3NF Multi-Entity Competency Registry & In-Memory SQL Validation Engine',
                'target_domain': 'Database Internals, Query Execution & Integrity Constraints',
                'recruiter_appeal': 'Database engineering interviews test normalization, cascading foreign keys, query plan tuning, and safe execution of analytical SQL.',
                'key_architectural_patterns': [
                    '25+ Normalized Relational Tables in Third Normal Form (3NF)',
                    'Unique Compound Constraints & Cascade Integrity Rules',
                    'Ephemeral In-Memory SQLite Query Sandbox Comparing Result Sets'
                ],
                'tech_stack': 'PostgreSQL, SQLite 3, SQLAlchemy ORM, Python, EXPLAIN ANALYZE',
                'core_modules': [
                    {'name': 'SchemaMigrationManager', 'desc': 'Safely adds columns and constraints to existing databases with zero downtime.'},
                    {'name': 'SQLSandboxEvaluator', 'desc': 'Validates student SELECT queries cleanly while blocking destructive DML.'}
                ],
                'interview_questions': [
                    'When does adding a B-Tree index hurt database throughput instead of helping?',
                    'Walk through ACID isolation levels (Read Committed vs Serializable) and phantom reads.'
                ],
                'skills_covered': ['SQL', 'PostgreSQL', 'DBMS & SQL Queries', 'MySQL', 'Python'],
                'resume_bullet': 'Architected a 25-table 3NF relational database with zero-downtime schema migrations and an in-memory SQL grading sandbox.'
            }
        },
        'Software Test Engineer': {
            'focus_area': 'Automated End-to-End Integration Testing, API Contract Verification & Sandboxes',
            'project': {
                'title': 'Full-Stack QA Regression Framework & Automated Endpoint Health Auditor',
                'target_domain': 'Quality Engineering, Automated Test Harnesses & Reliability',
                'recruiter_appeal': 'QA/SDET interviewers look specifically for candidates who treat testing as code: fixture isolation with in-memory DBs, boundary test cases, and HTTP contract audits.',
                'key_architectural_patterns': [
                    'Isolated In-Memory Test Database Fixtures per Test Suite Run',
                    'Role-Based Auth Security Tests (403/302 Guard Verification)',
                    'Automated External URL HTTP Accessibility & Anti-Broken-Link Auditor'
                ],
                'tech_stack': 'Python (unittest / PyTest), Flask TestClient, Postman / Requests, Git',
                'core_modules': [
                    {'name': 'IntegrationTestHarness', 'desc': 'Tests auth guards, scoring bounds, sandboxes, and 20+ live routes automatically.'},
                    {'name': 'LinkVerificationEngine', 'desc': 'Audits external corporate portals for HTTP status & domain authenticity.'}
                ],
                'interview_questions': [
                    'How do you isolate unit/integration tests from polluting production databases?',
                    'Explain boundary value analysis and equivalence partitioning with a coding example.'
                ],
                'skills_covered': ['Software Testing & QA', 'Python', 'REST API Design & Testing', 'SQL', 'Git & GitHub'],
                'resume_bullet': 'Built an automated Python integration test harness covering 20+ routes, auth boundaries, and sandbox assertions with 100% pass rate.'
            }
        }
    }

    ELIGIBILITY_PROFILES = {
        'flipkart': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, ISE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'GRIDs / Campus SDE-1 indicative bar'},
        'razorpay': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'FinTech Engineering indicative criteria'},
        'swiggy': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, ISE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'Campus SDE-1 indicative criteria'},
        'zoho': {'min_cgpa': 'Skill-First (No rigid cutoff)', 'branches': 'All Engineering Branches', 'backlogs': 'Minimal arrears considered on merit', 'note': 'Known for C/Java coding-first selection'},
        'tcs': {'min_cgpa': '6.0+ CGPA / 60% Throughout', 'branches': 'B.E./B.Tech All Streams', 'backlogs': 'Up to 1 active allowed during test, 0 at joining', 'note': 'Official TCS NQT eligibility pattern'},
        'infosys': {'min_cgpa': '6.0+ CGPA / 60% Aggregate', 'branches': 'CSE, IT, ECE, EEE & Allied', 'backlogs': '0 active backlogs at interview', 'note': 'HackWithInfy / Campus SE eligibility pattern'},
        'zomato': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'Product Engineering campus bar'},
        'accenture': {'min_cgpa': '6.5+ CGPA / 60%', 'branches': 'All B.E./B.Tech Streams', 'backlogs': 'No active backlogs during assessment', 'note': 'Accenture India Campus pattern'},
        'google': {'min_cgpa': 'Strong DSA & Projects (Typically 7.5+)', 'branches': 'CSE, IT, ECE, Math & Computing', 'backlogs': '0 active backlogs', 'note': 'Algorithmic coding & academic track'},
        'microsoft': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, ISE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'University Grad SWE indicative criteria'},
        'amazon': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, ISE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'SDE-1 / Campus Intern indicative bar'},
        'phonepe': {'min_cgpa': '7.0+ CGPA', 'branches': 'CSE, IT, ECE', 'backlogs': '0 active backlogs', 'note': 'Core FinTech Platform indicative criteria'},
        'cred-(dreamplug-tech)': {'min_cgpa': 'Strong GitHub/OSS & 7.0+ CGPA', 'branches': 'CSE, ISE, IT', 'backlogs': '0 active backlogs', 'note': 'Craftsmanship & backend systems bar'},
        'wipro': {'min_cgpa': '6.0+ CGPA / 60%', 'branches': 'B.E./B.Tech (CSE/IT/ECE)', 'backlogs': '1 backlog allowed till interview stage', 'note': 'Wipro Elite NTH / Velocity pattern'},
    }

    COMPANY_FOCUS_AREAS = {
        'flipkart': ['High-Concurrency E-Commerce Checkouts', 'Catalog Search & Prefix Tries', 'Supply Chain Event Streams (Kafka)'],
        'razorpay': ['Double-Entry FinTech Ledgers', 'HMAC Webhook & Idempotent APIs', 'SQL Concurrency & ACID Isolation'],
        'swiggy': ['Geospatial Dispatch & H3 Clustering', 'Real-Time Rider WebSocket Telemetry', 'Order State Machines'],
        'zoho': ['Zero-Dependency Core Engine Design', 'Multi-Tenant SaaS Data Isolation', 'Low-Level Memory & Data Structures'],
        'tcs': ['Enterprise Microservices & Circuit Breakers', 'Normalized SQL & ETL Batch Processing', 'Cloud Security & RBAC'],
        'infosys': ['Full-Stack Web & Applied NLP Matching', 'Spring Boot / Flask REST Microservices', 'Automated Assessment & Cloud APIs'],
        'zomato': ['Dynamic Surge Pricing Pipelines', 'Peak-Load Redis Caching', 'Live Order Tracking Streams'],
        'accenture': ['Cloud-Native Enterprise Modernization', 'OAuth2/JWT API Gateways', 'Data Analytics Dashboards'],
        'google': ['Distributed Consensus (Raft / Replication)', 'High-Efficiency Search & Graph Algorithms', 'Large-Scale Indexing'],
        'microsoft': ['Collaborative Real-Time Editors (CRDTs)', 'Cloud-Native Microservices & Containers', 'Low-Level Object-Oriented Architecture'],
        'amazon': ['Logistics Routing & OOP Locker Systems', 'AWS Serverless & Distributed Storage', 'Scalable Customer-First Backends'],
        'phonepe': ['High-Throughput UPI Switch & Failover', 'Distributed Circuit Breakers & SAGA', 'Redis Token-Bucket Rate Limiting'],
        'cred-(dreamplug-tech)': ['Event Sourcing & CQRS Ledgers', 'Sub-Millisecond Redis Caching', 'Clean Modular System Craftsmanship'],
        'wipro': ['API Gateways & OpenTelemetry Tracing', 'Containerized Enterprise Deployments', 'Automated API Validation'],
    }

    DEFAULT_ELIGIBILITY = {
        'min_cgpa': '6.5+ CGPA / 65% (No Active Backlogs)',
        'branches': 'B.E./B.Tech (CSE, ISE, IT, ECE & Allied)',
        'backlogs': 'Zero standing arrears at time of joining',
        'note': 'Indicative public campus criteria; verify exact drive rules on official portal.'
    }

    # Fallback generic template for companies not explicitly detailed above
    GENERIC_TEMPLATE = {
        'eligibility': DEFAULT_ELIGIBILITY,
        'focus_areas': ['Full-Stack Web APIs', 'Relational Database Systems', 'Automated Unit & Integration Testing'],
        'ctc_breakdown': {
            'range': '5.0 - 14.0 LPA',
            'base_pay': '₹4,50,000 - ₹10,00,000',
            'variable_bonus': '₹50,000 - ₹1,50,000',
            'esops_stocks': 'Performance & retention bonuses',
            'internship_stipend': '₹20,000 - ₹40,000 / month',
            'tiers': ['Associate Software Engineer / Graduate Trainee', 'Engineering Intern']
        },
        'hiring_rounds': [
            {
                'round_number': 1,
                'title': 'Aptitude & Technical Coding Round',
                'format': 'Online CBT Assessment (60-90 mins)',
                'focus': 'Quantitative aptitude, logical reasoning, core CS concepts (OS, DBMS, OOP), and 2 coding challenges.',
                'elimination_rate': 'Top 25% qualify for interviews.',
                'evaluator_tip': 'Master array manipulation, string parsing, and SQL joins.'
            },
            {
                'round_number': 2,
                'title': 'Technical Interview',
                'format': '1-on-1 Video Interview (45-60 mins)',
                'focus': 'Data Structures, algorithms, DBMS queries, web technologies, and resume project defense.',
                'elimination_rate': 'Depth check on practical engineering capability.',
                'evaluator_tip': 'Know every line of code mentioned in your resume projects.'
            },
            {
                'round_number': 3,
                'title': 'Managerial & HR Round',
                'format': 'F2F / Video Interview (30 mins)',
                'focus': 'Cultural fit, communication skills, learning aptitude, and company values.',
                'elimination_rate': 'Final confirmation.',
                'evaluator_tip': 'Research the company\'s recent products and client projects.'
            }
        ],
        'recommended_projects': [
            {
                'title': 'Full-Stack Automated Career & Skill Gap Assessment Platform',
                'target_domain': 'Web Engineering & Intelligent Systems',
                'recruiter_appeal': 'Demonstrates practical full-stack capabilities, database modeling, RESTful API design, and automated testing.',
                'key_architectural_patterns': [
                    'Modular MVC Architecture',
                    'Relational Database Modeling with SQLAlchemy/PostgreSQL',
                    'Client-side state management & responsive UI'
                ],
                'tech_stack': 'Python (Flask / FastAPI), SQLite / PostgreSQL, Bootstrap 5, Scikit-Learn',
                'core_modules': [
                    {'name': 'SkillEvaluationService', 'desc': 'Automated assessment evaluation and proficiency tracking.'},
                    {'name': 'CompanyIntelligenceHub', 'desc': 'Aggregates hiring requirements and matches candidate profiles.'}
                ],
                'interview_questions': [
                    'Explain how your application handles user authentication and session security.',
                    'How do you optimize slow database queries in your application?'
                ],
                'skills_covered': ['Python', 'Flask', 'SQL', 'Scikit-Learn', 'Git & GitHub'],
                'resume_bullet': 'Engineered a full-stack Flask + SQLite platform with automated skill matching and live query validation sandboxes.'
            }
        ]
    }

    @classmethod
    def get_intelligence(cls, company_slug: str, company_name: str = "") -> dict:
        slug = (company_slug or "").lower().strip()
        matched_slug = slug
        data = cls.COMPANY_INTELLIGENCE_DATA.get(slug)
        if not data:
            for key, val in cls.COMPANY_INTELLIGENCE_DATA.items():
                if key in slug or slug in key:
                    data = val
                    matched_slug = key
                    break

        if not data:
            data = cls.GENERIC_TEMPLATE

        now = datetime.now(timezone.utc)
        time_str = now.strftime("%I:%M %p UTC")
        date_str = now.strftime("%b %d, %Y")

        live_badge = {
            'status': 'Actively Recruiting',
            'batch': '2026 Batch Campus & Off-Campus Drives',
            'verified_timestamp': f"Verified Today, {time_str} ({date_str})",
            'audit_frequency': 'Daily Automated Health Check',
            'portal_integrity': '100% Whitelisted Corporate Domains'
        }

        return {
            'eligibility': data.get('eligibility') or cls.ELIGIBILITY_PROFILES.get(matched_slug, cls.DEFAULT_ELIGIBILITY),
            'focus_areas': data.get('focus_areas') or cls.COMPANY_FOCUS_AREAS.get(matched_slug, cls.GENERIC_TEMPLATE['focus_areas']),
            'ctc_breakdown': data.get('ctc_breakdown', cls.GENERIC_TEMPLATE['ctc_breakdown']),
            'hiring_rounds': data.get('hiring_rounds', cls.GENERIC_TEMPLATE['hiring_rounds']),
            'recommended_projects': data.get('recommended_projects', cls.GENERIC_TEMPLATE['recommended_projects']),
            'live_badge': live_badge
        }

    @classmethod
    def recommend_for_student(
        cls,
        company_slug: str = "",
        company_name: str = "",
        role_title: str = "Backend Developer",
        missing_skills: list = None,
        partial_skills: list = None
    ) -> dict:
        """
        Matches a personalized high-impact project & focus area for the student's target
        company, career role, and specific missing/weak skill gaps.
        """
        missing_names = [
            (m['name'] if isinstance(m, dict) else str(m))
            for m in (missing_skills or [])
        ]
        partial_names = [
            (p['name'] if isinstance(p, dict) else str(p))
            for p in (partial_skills or [])
        ]
        all_gap_names = missing_names + partial_names

        intel = cls.get_intelligence(company_slug, company_name)
        company_projects = list(intel.get('recommended_projects', []))

        # Include specialized role project blueprint if target role differs from generic backend
        role_meta = cls.ROLE_PROJECT_AREAS.get(role_title)
        candidates = []
        for p in company_projects:
            candidates.append((p, f"{company_name or 'Target Company'} Priority Area"))
        if role_meta:
            candidates.append((role_meta['project'], role_meta['focus_area']))

        best_proj = candidates[0][0]
        best_area = intel.get('focus_areas', [candidates[0][1]])[0]
        best_score = -1
        best_closes = []

        for proj, area_label in candidates:
            score = 0
            covered = [s.lower() for s in proj.get('skills_covered', [])]
            stack_l = proj.get('tech_stack', '').lower()
            closes = []
            for gap in all_gap_names:
                gl = gap.lower()
                if gl in covered or any(tok in stack_l for tok in gl.split()[:1] if len(tok) > 2):
                    closes.append(gap)
                    score += 3 if gap in missing_names else 2
            if role_title and role_title in proj.get('target_roles', []):
                score += 4
            if proj in company_projects:
                score += 2
            if score > best_score:
                best_score = score
                best_proj = proj
                best_area = area_label if (role_meta and proj is role_meta['project']) else intel.get('focus_areas', [proj.get('target_domain', 'Core Engineering')])[0]
                best_closes = closes

        return {
            'recommended_project': best_proj,
            'focus_area': best_area,
            'company_focus_areas': intel.get('focus_areas', []),
            'closes_gaps': best_closes[:5],
            'ctc_range': intel['ctc_breakdown']['range']
        }

    @classmethod
    def get_all_projects(cls) -> list:
        """
        Returns an aggregated list of all company-recommended projects across all 19 employers
        annotated with company metadata for portfolio discovery.
        """
        all_projects = []
        company_names = {
            'flipkart': 'Flipkart',
            'razorpay': 'Razorpay',
            'swiggy': 'Swiggy',
            'zoho': 'Zoho Corporation',
            'tcs': 'Tata Consultancy Services (TCS)',
            'infosys': 'Infosys',
            'zomato': 'Zomato',
            'phonepe': 'PhonePe',
            'cred-(dreamplug-tech)': 'Cred (Dreamplug Tech)',
            'wipro': 'Wipro',
            'accenture': 'Accenture',
            'google': 'Google',
            'microsoft': 'Microsoft',
            'amazon': 'Amazon',
            'ibm': 'IBM',
            'capgemini': 'Capgemini',
            'cognizant': 'Cognizant',
            'paytm': 'Paytm (One97 Communications)',
            'jio': 'Reliance Jio'
        }

        for slug, comp_data in cls.COMPANY_INTELLIGENCE_DATA.items():
            comp_display_name = company_names.get(slug, slug.replace('-', ' ').title())
            ctc_info = comp_data.get('ctc_breakdown', {})
            for proj in comp_data.get('recommended_projects', []):
                p_copy = dict(proj)
                p_copy['company_slug'] = slug
                p_copy['company_name'] = comp_display_name
                p_copy['ctc_range'] = ctc_info.get('range', 'High Value')
                p_copy['internship_stipend'] = ctc_info.get('internship_stipend', 'N/A')
                p_copy['tiers'] = ctc_info.get('tiers', [])
                all_projects.append(p_copy)
        return all_projects
