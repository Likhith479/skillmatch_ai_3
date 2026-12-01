from flask import Blueprint, render_template, request, jsonify, g
from app.routes.auth import login_required
from app.models import db, SkillAssessment, AssessmentQuestion, JobRole, MockInterviewAttempt
from app.ai.interview_simulator import InterviewSimulator

placement_bp = Blueprint('placement', __name__)

@placement_bp.route('/')
@login_required
def index():
    student = g.student
    target_role = student.target_role if student else None

    # Load placement assessments
    assessments = SkillAssessment.query.all()

    # Placement Mock Interview Bank (Structured Curated CSE Questions)
    mock_interviews = [
        {
            'category': 'Data Structures & Algorithms',
            'question': 'How would you detect and break a cycle in a singly linked list?',
            'difficulty': 'Medium',
            'core_concept': "Floyd's Cycle-Finding Algorithm (Fast & Slow Pointers)",
            'model_answer': """Use two pointers moving at different speeds: slow moves 1 step at a time, fast moves 2 steps.
1. If fast reaches NULL, there is no cycle.
2. If slow == fast at any node, a cycle is confirmed.
3. To remove the cycle: Keep slow at the meeting point and reset fast to head. Move both pointers 1 step at a time until slow.next == fast.next. Set slow.next = NULL.""",
            'interview_tip': 'Always mention both time complexity O(n) and auxiliary space O(1), and discuss edge cases like an empty list or single-node cycle.'
        },
        {
            'category': 'DBMS & SQL',
            'question': 'What are ACID properties in relational databases and how does indexing affect write throughput?',
            'difficulty': 'Medium',
            'core_concept': 'Atomicity, Consistency, Isolation, Durability & B-Tree Index Maintenance',
            'model_answer': """ACID ensures transaction reliability:
- Atomicity: All-or-nothing execution.
- Consistency: State transitions preserve database integrity constraints.
- Isolation: Concurrent transactions do not cross-contaminate intermediate states.
- Durability: Committed transactions persist even across sudden power failures.
Effect on Indexes: While indexes accelerate SELECT queries via B-Tree binary search, each INSERT/UPDATE/DELETE requires updating all associated index trees, adding I/O overhead to write operations.""",
            'interview_tip': 'Explain the trade-off between read-heavy vs write-heavy architectures.'
        },
        {
            'category': 'Operating Systems',
            'question': 'What is Deadlock, what are the four Coffman conditions, and how can it be avoided?',
            'difficulty': 'Hard',
            'core_concept': 'Deadlock, Coffman Conditions, Banker\'s Algorithm',
            'model_answer': """A deadlock occurs when a set of concurrent processes are blocked because each holds a resource and waits for another resource held by another process.
The 4 Necessary Coffman Conditions:
1. Mutual Exclusion (unsharable resources)
2. Hold and Wait
3. No Preemption
4. Circular Wait
Avoidance: Use Banker's algorithm to ensure the system remains in a safe state, or prevent circular wait by enforcing a strict global order on resource acquisition.""",
            'interview_tip': 'Mention real-world examples like mutex deadlocks in multithreaded C++ or Java.'
        },
        {
            'category': 'Computer Networks',
            'question': 'Explain what happens from a networking perspective when you enter https://www.google.com in a browser.',
            'difficulty': 'Comprehensive',
            'core_concept': 'DNS Resolution, TCP 3-Way Handshake, TLS/SSL Handshake, HTTP Request/Response',
            'model_answer': """1. DNS Lookup: Browser checks local cache, then OS resolver queries recursive DNS servers to resolve hostname to IP.
2. TCP 3-Way Handshake: SYN -> SYN-ACK -> ACK packets negotiate sequence numbers.
3. TLS 1.3 Handshake: Client Hello -> Server Hello + Certificate -> Key exchange via Diffie-Hellman -> Session encrypted.
4. HTTP GET: Browser transmits encrypted HTTP GET request.
5. Server Response: Web server/load balancer routes to reverse proxy and returns HTTP 200 with HTML stream.
6. Browser Rendering: DOM tree, CSSOM tree, Layout, and Paint phases execute.""",
            'interview_tip': 'Interviewers love this question because it touches every layer of the network protocol stack.'
        },
        {
            'category': 'System Design & Web',
            'question': 'How does horizontal scaling differ from vertical scaling, and how does a reverse proxy fit in?',
            'difficulty': 'Medium',
            'core_concept': 'Scalability, Load Balancing, NGINX / Envoy Reverse Proxies',
            'model_answer': """- Vertical Scaling (Scale Up): Adding CPU, RAM, or NVMe storage to a single server instance. Limited by hardware caps and single point of failure.
- Horizontal Scaling (Scale Out): Adding multiple instances in parallel behind a load balancer. Provides fault tolerance and elastic scaling.
- Reverse Proxy: Sits in front of backend servers to perform SSL termination, rate limiting, static asset caching, and distributes traffic evenly via round-robin or least-connections.""",
            'interview_tip': 'Mention stateless application servers paired with distributed caching like Redis.'
        }
    ]

    # Aptitude Practice Questions
    aptitude_questions = [
        {
            'id': 1,
            'topic': 'Quantitative Aptitude — Time and Work',
            'question': 'A can complete a project in 12 days and B can complete it in 18 days. If they work together, in how many days will the project be completed?',
            'options': ['7.2 days', '6.5 days', '8.0 days', '7.5 days'],
            'correct': '7.2 days',
            'explanation': 'A does 1/12 per day, B does 1/18 per day. Combined rate = 1/12 + 1/18 = (3+2)/36 = 5/36 per day. Days required = 36/5 = 7.2 days.'
        },
        {
            'id': 2,
            'topic': 'Logical Reasoning — Syllogism',
            'question': 'Statements: All developers are engineers. Some engineers are designers. Conclusion: (I) Some developers are designers. (II) Some designers are engineers.',
            'options': ['Only conclusion II follows', 'Only conclusion I follows', 'Both I and II follow', 'Neither follows'],
            'correct': 'Only conclusion II follows',
            'explanation': 'Since some engineers are designers, the converse "some designers are engineers" is always true (II). Developers and designers have no definite intersection.'
        },
        {
            'id': 3,
            'topic': 'Quantitative Aptitude — Probability',
            'question': 'Two fair six-sided dice are rolled simultaneously. What is the probability that the sum of the numbers is 8?',
            'options': ['5/36', '1/6', '7/36', '1/9'],
            'correct': '5/36',
            'explanation': 'Total outcomes = 36. Favorable pairs: (2,6), (3,5), (4,4), (5,3), (6,2) -> 5 outcomes. Probability = 5/36.'
        }
    ]

    interview_history = []
    if student:
        interview_history = MockInterviewAttempt.query.filter_by(student_id=student.id).order_by(MockInterviewAttempt.created_at.desc()).limit(6).all()

    return render_template(
        'placement/index.html',
        student=student,
        target_role=target_role,
        assessments=assessments,
        mock_interviews=mock_interviews,
        aptitude_questions=aptitude_questions,
        simulator_questions=InterviewSimulator.QUESTIONS,
        interview_history=interview_history
    )

@placement_bp.route('/simulator/evaluate', methods=['POST'])
@login_required
def evaluate_interview_response():
    data = request.get_json() or {}
    q_key = data.get('question_key', 'dsa_cycle')
    answer = data.get('answer', '')

    result = InterviewSimulator.evaluate_response(q_key, answer)

    if g.student and len(answer.strip()) >= 15:
        try:
            att = MockInterviewAttempt(
                student_id=g.student.id,
                question_key=q_key,
                question_title=result.get('question_title', q_key),
                answer_text=answer.strip(),
                score=int(result.get('score', 0)),
                verdict=result.get('verdict', 'Evaluated')
            )
            db.session.add(att)
            db.session.commit()
            result['saved'] = True
        except Exception:
            db.session.rollback()

    return jsonify(result)
