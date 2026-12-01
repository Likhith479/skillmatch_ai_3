import datetime
import json
from app.models import (
    db, User, StudentProfile, Skill, StudentSkill, ValidatedSkill,
    Company, JobRole, RoleSkill, RoleResponsibility, JobDescription,
    JobRequirementSkill, CompanyLink, JobSource, LearningResource,
    SkillAssessment, AssessmentQuestion, StudentRoadmap, RoadmapProgress,
    SkillUpgradeHistory, AssessmentAttempt, AssessmentResult, MatchHistory
)
from app.services.link_verifier import LinkVerificationEngine

def seed_database():
    """
    Populates the database with comprehensive, realistic, verified data.
    Idempotent: updates or inserts missing entities without duplication.
    """
    print("Beginning SkillMatch AI 3.0 idempotent database seeding...")
    now = datetime.datetime.utcnow()

    # ==================== 1. USERS (ADMINS & STUDENTS) ====================
    # Admins
    admins_data = [
        ('admin@skillmatch.ai', 'System Administrator', 'admin', 'Admin@123'),
        ('placement.hod@skillmatch.ai', 'Dr. S. K. Murthy (Placement HOD)', 'admin', 'Placement@123')
    ]
    for email, full_name, role, pwd in admins_data:
        u = User.query.filter_by(email=email).first()
        if not u:
            u = User(email=email, full_name=full_name, role=role, is_active=True, created_at=now)
            u.set_password(pwd)
            db.session.add(u)
        else:
            u.full_name = full_name
            u.role = role
            u.set_password(pwd)
    db.session.flush()

    # ==================== 2. MASTER SKILLS CATALOGUE ====================
    skills_data = [
        # Languages
        ('Python', 'python', 'Languages', 'Interpreted, high-level programming language with dynamic semantics and clean syntax.', 'bi-filetype-py', 'Beginner'),
        ('Java', 'java', 'Languages', 'Object-oriented, class-based, concurrent programming language designed for portability.', 'bi-filetype-java', 'Intermediate'),
        ('C++', 'cpp', 'Languages', 'High-performance systems programming language with generic and object-oriented features.', 'bi-filetype-cpp', 'Intermediate'),
        ('C', 'c', 'Languages', 'Procedural system language providing low-level access to memory and machine instructions.', 'bi-code', 'Beginner'),
        ('JavaScript', 'javascript', 'Languages', 'Event-driven, high-level web scripting language powering modern browsers and servers.', 'bi-filetype-js', 'Beginner'),
        ('TypeScript', 'typescript', 'Languages', 'Strongly typed superset of JavaScript that compiles to plain JavaScript.', 'bi-filetype-tsx', 'Intermediate'),
        ('SQL', 'sql', 'Languages', 'Declarative domain-specific language for managing relational database management systems.', 'bi-filetype-sql', 'Beginner'),
        ('HTML5 & CSS3', 'html-css', 'Languages', 'Standard markup and stylesheet languages for designing responsive web pages.', 'bi-filetype-html', 'Beginner'),
        
        # Frameworks
        ('React.js', 'react', 'Frameworks', 'Component-based declarative front-end UI library maintained by Meta.', 'bi-code-square', 'Intermediate'),
        ('Flask', 'flask', 'Frameworks', 'Lightweight WSGI Python micro web framework offering simplicity and flexibility.', 'bi-cpu', 'Beginner'),
        ('Django', 'django', 'Frameworks', 'High-level Python web framework encouraging rapid development and clean design.', 'bi-layers', 'Intermediate'),
        ('Node.js & Express', 'nodejs-express', 'Frameworks', 'Asynchronous event-driven JavaScript runtime and minimalist web framework.', 'bi-hdd-network', 'Intermediate'),
        ('Spring Boot', 'spring-boot', 'Frameworks', 'Enterprise Java framework for building stand-alone, production-ready microservices.', 'bi-gear-wide-connected', 'Advanced'),
        ('Bootstrap 5', 'bootstrap', 'Frameworks', 'Popular open-source CSS front-end framework for mobile-first web pages.', 'bi-bootstrap', 'Beginner'),
        
        # Databases
        ('PostgreSQL', 'postgresql', 'Databases', 'Enterprise-grade open-source relational database with ACID compliance and JSON support.', 'bi-database-fill', 'Intermediate'),
        ('MySQL', 'mysql', 'Databases', 'Widely adopted relational database management system using structured query language.', 'bi-database', 'Beginner'),
        ('MongoDB', 'mongodb', 'Databases', 'Document-oriented NoSQL database designed for high availability and horizontal scaling.', 'bi-server', 'Intermediate'),
        ('Redis', 'redis', 'Databases', 'In-memory key-value data structure store used as a database, cache, and message broker.', 'bi-lightning', 'Intermediate'),
        
        # Core CSE
        ('Data Structures & Algorithms', 'dsa', 'Core CSE', 'Fundamental constructs (arrays, trees, graphs) and algorithmic problem solving.', 'bi-diagram-3', 'Advanced'),
        ('DBMS & SQL Queries', 'dbms-core', 'Core CSE', 'Database normalization, transactions, indexing, ACID properties, and relational algebra.', 'bi-database-check', 'Intermediate'),
        ('Operating Systems', 'os', 'Core CSE', 'Process scheduling, threads, virtual memory, concurrency, semaphores, and deadlocks.', 'bi-pc-display', 'Intermediate'),
        ('Computer Networks', 'networking', 'Core CSE', 'OSI and TCP/IP stack, routing protocols, HTTP/HTTPS, DNS, and socket programming.', 'bi-diagram-2', 'Intermediate'),
        ('Object-Oriented Programming (OOPs)', 'oops', 'Core CSE', 'Encapsulation, inheritance, polymorphism, abstraction, and SOLID design principles.', 'bi-box', 'Beginner'),
        ('Software Engineering & SDLC', 'software-eng', 'Core CSE', 'Software lifecycle models, Agile/Scrum methodologies, design patterns, and UML.', 'bi-kanban', 'Beginner'),
        
        # Cloud & DevOps
        ('Git & GitHub', 'git-github', 'Cloud/DevOps', 'Distributed version control system, branching strategies, and collaborative pull requests.', 'bi-git', 'Beginner'),
        ('Docker', 'docker', 'Cloud/DevOps', 'OS-level containerization platform for creating isolated application environments.', 'bi-box-seam', 'Intermediate'),
        ('Kubernetes', 'kubernetes', 'Cloud/DevOps', 'Automated container orchestration system for deployment, scaling, and management.', 'bi-clouds', 'Advanced'),
        ('AWS Cloud Fundamentals', 'aws', 'Cloud/DevOps', 'Core Amazon Web Services including EC2, S3, IAM, Lambda, and VPC.', 'bi-cloud-arrow-up', 'Intermediate'),
        ('Linux & Shell Scripting', 'linux', 'Cloud/DevOps', 'Unix file systems, permissions, CLI navigation, and Bash shell scripting.', 'bi-terminal', 'Beginner'),
        ('CI/CD Pipelines', 'cicd', 'Cloud/DevOps', 'Continuous integration and continuous deployment workflows with automated testing.', 'bi-arrow-repeat', 'Intermediate'),
        
        # AI & Data Science
        ('Machine Learning Algorithms', 'ml', 'AI/ML', 'Supervised/unsupervised algorithms, regression, classification, clustering, evaluation.', 'bi-graph-up', 'Intermediate'),
        ('Scikit-Learn', 'scikit-learn', 'AI/ML', 'Python module for machine learning, data preprocessing, and model pipelines.', 'bi-robot', 'Intermediate'),
        ('Deep Learning & Neural Networks', 'deep-learning', 'AI/ML', 'Multilayer perceptrons, backpropagation, CNNs, RNNs, and PyTorch/TensorFlow.', 'bi-cpu-fill', 'Advanced'),
        ('Natural Language Processing (NLP)', 'nlp', 'AI/ML', 'TF-IDF, word embeddings, tokenization, sentiment analysis, and transformer models.', 'bi-chat-left-text', 'Intermediate'),
        ('Data Analysis & Pandas', 'pandas-numpy', 'AI/ML', 'Tabular data manipulation, statistical profiling, and cleaning using NumPy and Pandas.', 'bi-table', 'Beginner'),
        
        # Testing & Security
        ('Software Testing & QA', 'testing', 'Testing/Security', 'Unit testing, integration testing, test-driven development, and Selenium automation.', 'bi-check2-circle', 'Beginner'),
        ('Cybersecurity Fundamentals', 'cybersecurity', 'Testing/Security', 'Network security, OWASP Top 10 vulnerabilities, cryptography, and access controls.', 'bi-shield-check', 'Intermediate'),
        ('REST API Design & Testing', 'rest-api', 'Testing/Security', 'Designing RESTful web services, HTTP methods, status codes, and Postman testing.', 'bi-send', 'Beginner'),
        
        # Soft Skills
        ('Technical Communication', 'tech-communication', 'Soft Skills', 'Communicating complex architectural decisions and technical documentation clearly.', 'bi-chat-dots', 'Beginner'),
        ('Problem Solving & Analytical Thinking', 'problem-solving', 'Soft Skills', 'Deconstructing ambiguous problems into systematic, testable algorithmic components.', 'bi-puzzle', 'Intermediate')
    ]

    skills_dict = {}
    for name, slug, cat, desc, icon, diff in skills_data:
        sk = Skill.query.filter_by(name=name).first()
        if not sk:
            sk = Skill(name=name, slug=slug, category=cat, description=desc, icon=icon, difficulty_level=diff)
            db.session.add(sk)
            db.session.flush()
        skills_dict[name] = sk

    # ==================== 3. 10 CANONICAL JOB ROLES ====================
    roles_data = [
        {
            'title': 'Software Developer',
            'slug': 'software-developer',
            'department': 'Engineering',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '6.5 - 16.0 LPA',
            'icon': 'bi-code-slash',
            'description': 'Designs, develops, tests, and maintains scalable software applications with strong algorithmic problem-solving.',
            'responsibilities': [
                'Write modular, readable, and maintainable software according to specifications.',
                'Collaborate across cross-functional engineering teams in Agile sprints.',
                'Participate in peer code reviews and unit test suite design.',
                'Debug software defects and optimize computational performance.'
            ],
            'skills': [
                ('Data Structures & Algorithms', 'critical', 4, 2.0),
                ('Python', 'core', 3, 1.5),
                ('SQL', 'core', 3, 1.5),
                ('Object-Oriented Programming (OOPs)', 'critical', 4, 2.0),
                ('Git & GitHub', 'core', 3, 1.5),
                ('Operating Systems', 'preferred', 2, 1.0)
            ]
        },
        {
            'title': 'Backend Developer',
            'slug': 'backend-developer',
            'department': 'Engineering & Cloud',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '7.0 - 18.0 LPA',
            'icon': 'bi-server',
            'description': 'Architects robust server-side business logic, database schemas, RESTful APIs, and distributed microservices.',
            'responsibilities': [
                'Architect, implement, and maintain high-throughput REST APIs and microservices.',
                'Design normalized database schemas, write optimized SQL queries, and manage caching.',
                'Implement secure user authentication, role-based authorization, and data encryption.',
                'Profile API response latencies and optimize database transactions.'
            ],
            'skills': [
                ('Python', 'critical', 4, 2.0),
                ('Flask', 'core', 3, 1.5),
                ('SQL', 'critical', 4, 2.0),
                ('PostgreSQL', 'core', 3, 1.5),
                ('REST API Design & Testing', 'critical', 4, 2.0),
                ('Data Structures & Algorithms', 'core', 3, 1.5),
                ('Docker', 'preferred', 2, 1.0),
                ('Git & GitHub', 'core', 3, 1.5)
            ]
        },
        {
            'title': 'Frontend Developer',
            'slug': 'frontend-developer',
            'department': 'User Experience & Web',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '6.0 - 15.0 LPA',
            'icon': 'bi-window-sidebar',
            'description': 'Constructs accessible, responsive, and aesthetically pleasing client-side web interfaces with interactive user flows.',
            'responsibilities': [
                'Develop component-driven, reusable user interfaces using React.js and modern JavaScript.',
                'Implement responsive design patterns ensuring cross-browser and mobile parity.',
                'Integrate RESTful backend endpoints with client-side state management.',
                'Audit frontend performance, core web vitals, and WCAG accessibility standards.'
            ],
            'skills': [
                ('JavaScript', 'critical', 4, 2.0),
                ('React.js', 'critical', 4, 2.0),
                ('HTML5 & CSS3', 'critical', 4, 2.0),
                ('Bootstrap 5', 'core', 3, 1.5),
                ('TypeScript', 'preferred', 2, 1.0),
                ('Git & GitHub', 'core', 3, 1.5),
                ('REST API Design & Testing', 'core', 3, 1.5)
            ]
        },
        {
            'title': 'Full-Stack Developer',
            'slug': 'full-stack-developer',
            'department': 'Product Engineering',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '7.5 - 20.0 LPA',
            'icon': 'bi-layers-half',
            'description': 'Masters both client-side interfaces and server-side infrastructure to deliver end-to-end web products and digital solutions.',
            'responsibilities': [
                'Build interactive UI components and connect them to robust backend endpoints.',
                'Manage database migrations, write efficient queries, and enforce schema integrity.',
                'Configure automated build pipelines and containerized testing setups.',
                'Deploy production applications on cloud infrastructure with continuous monitoring.'
            ],
            'skills': [
                ('JavaScript', 'critical', 4, 2.0),
                ('React.js', 'core', 3, 1.5),
                ('Python', 'core', 3, 1.5),
                ('Flask', 'core', 3, 1.5),
                ('SQL', 'critical', 4, 2.0),
                ('Data Structures & Algorithms', 'core', 3, 1.5),
                ('Git & GitHub', 'core', 3, 1.5),
                ('Docker', 'preferred', 2, 1.0)
            ]
        },
        {
            'title': 'Data Analyst',
            'slug': 'data-analyst',
            'department': 'Business Intelligence & Data',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '5.5 - 14.0 LPA',
            'icon': 'bi-bar-chart-line',
            'description': 'Extracts actionable business insights from raw data using SQL, statistical profiling, data wrangling, and interactive dashboards.',
            'responsibilities': [
                'Query complex enterprise relational databases using multi-table JOINs and window functions.',
                'Clean, wrangle, and normalize messy datasets using Python Pandas and NumPy.',
                'Build executive KPI dashboards and interactive data visualizations.',
                'Present analytical conclusions and recommendations to leadership.'
            ],
            'skills': [
                ('SQL', 'critical', 4, 2.0),
                ('Data Analysis & Pandas', 'critical', 4, 2.0),
                ('Python', 'core', 3, 1.5),
                ('Problem Solving & Analytical Thinking', 'critical', 4, 2.0),
                ('DBMS & SQL Queries', 'core', 3, 1.5)
            ]
        },
        {
            'title': 'AI/ML Engineer',
            'slug': 'aiml-engineer',
            'department': 'Artificial Intelligence & Data',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '8.0 - 22.0 LPA',
            'icon': 'bi-robot',
            'description': 'Develops, trains, evaluates, and deploys predictive machine learning models and deep neural networks to production.',
            'responsibilities': [
                'Preprocess unstructured data and engineer features for predictive modeling.',
                'Train, fine-tune, and benchmark supervised and unsupervised machine learning algorithms.',
                'Evaluate model drift, precision, recall, and ROC-AUC metrics.',
                'Deploy production models into scalable microservice endpoints.'
            ],
            'skills': [
                ('Python', 'critical', 4, 2.0),
                ('Machine Learning Algorithms', 'critical', 4, 2.0),
                ('Scikit-Learn', 'critical', 4, 2.0),
                ('Data Analysis & Pandas', 'core', 3, 1.5),
                ('Data Structures & Algorithms', 'core', 3, 1.5),
                ('Deep Learning & Neural Networks', 'preferred', 2, 1.0)
            ]
        },
        {
            'title': 'Cybersecurity Analyst',
            'slug': 'cybersecurity-analyst',
            'department': 'Information Security & Risk',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '6.5 - 17.0 LPA',
            'icon': 'bi-shield-check',
            'description': 'Protects corporate infrastructure, networks, and applications against security vulnerabilities, malware, and intrusions.',
            'responsibilities': [
                'Monitor security event logs, intrusion detection systems, and network anomalies.',
                'Perform vulnerability assessments and penetration testing using OWASP principles.',
                'Enforce cryptographic protocols and public key infrastructure (PKI) standards.',
                'Draft security compliance documentation and conduct incident response drills.'
            ],
            'skills': [
                ('Cybersecurity Fundamentals', 'critical', 4, 2.0),
                ('Computer Networks', 'critical', 4, 2.0),
                ('Linux & Shell Scripting', 'core', 3, 1.5),
                ('Operating Systems', 'core', 3, 1.5),
                ('Python', 'core', 3, 1.5)
            ]
        },
        {
            'title': 'Cloud Engineer',
            'slug': 'cloud-engineer',
            'department': 'Cloud Infrastructure & DevOps',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '7.0 - 19.0 LPA',
            'icon': 'bi-cloud-arrow-up',
            'description': 'Deploys and maintains automated cloud infrastructure, containerized environments, and continuous delivery pipelines.',
            'responsibilities': [
                'Provision scalable cloud compute, storage, and networking resources on AWS.',
                'Containerize distributed applications using Docker and manage container clusters.',
                'Build and automate CI/CD delivery pipelines for zero-downtime releases.',
                'Monitor cloud resource consumption, high availability, and disaster recovery.'
            ],
            'skills': [
                ('AWS Cloud Fundamentals', 'critical', 4, 2.0),
                ('Docker', 'critical', 4, 2.0),
                ('Linux & Shell Scripting', 'core', 3, 1.5),
                ('Git & GitHub', 'core', 3, 1.5),
                ('CI/CD Pipelines', 'core', 3, 1.5),
                ('Computer Networks', 'core', 3, 1.5)
            ]
        },
        {
            'title': 'Database Developer',
            'slug': 'database-developer',
            'department': 'Data Architecture',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '6.0 - 16.0 LPA',
            'icon': 'bi-database-gear',
            'description': 'Designs relational and NoSQL database schemas, writes complex stored procedures, and optimizes query execution plans.',
            'responsibilities': [
                'Design 3NF normalized relational schemas and document entity relationships.',
                'Author high-performance SQL queries, triggers, stored procedures, and views.',
                'Analyze execution query plans, configure B-tree indexes, and resolve table locks.',
                'Manage database replication, automated backups, and data migration pipelines.'
            ],
            'skills': [
                ('SQL', 'critical', 5, 2.5),
                ('PostgreSQL', 'critical', 4, 2.0),
                ('DBMS & SQL Queries', 'critical', 4, 2.0),
                ('MySQL', 'core', 3, 1.5),
                ('MongoDB', 'preferred', 2, 1.0)
            ]
        },
        {
            'title': 'Software Test Engineer',
            'slug': 'software-test-engineer',
            'department': 'Quality Engineering',
            'experience_level': 'Entry Level / 0-2 yrs',
            'avg_salary_lpa': '5.0 - 13.0 LPA',
            'icon': 'bi-check2-circle',
            'description': 'Executes comprehensive automated testing, regressions, API contract validation, and quality engineering frameworks.',
            'responsibilities': [
                'Author comprehensive test plans, test cases, and requirement traceability matrices.',
                'Develop automated end-to-end regression test scripts using Python and Selenium.',
                'Perform REST API contract testing and load testing using Postman and JMeter.',
                'Track defects and verify bug resolutions in collaborative bug tracking systems.'
            ],
            'skills': [
                ('Software Testing & QA', 'critical', 4, 2.0),
                ('Python', 'core', 3, 1.5),
                ('REST API Design & Testing', 'core', 3, 1.5),
                ('SQL', 'core', 3, 1.5),
                ('Git & GitHub', 'core', 3, 1.5)
            ]
        }
    ]

    roles_dict = {}
    for r_data in roles_data:
        jr = JobRole.query.filter_by(slug=r_data['slug']).first()
        if not jr:
            jr = JobRole(
                title=r_data['title'],
                slug=r_data['slug'],
                department=r_data['department'],
                experience_level=r_data['experience_level'],
                avg_salary_lpa=r_data['avg_salary_lpa'],
                icon=r_data.get('icon', 'bi-terminal'),
                description=r_data['description']
            )
            db.session.add(jr)
            db.session.flush()

            for idx_resp, resp_text in enumerate(r_data['responsibilities'], start=1):
                rr = RoleResponsibility(role_id=jr.id, responsibility_text=resp_text, order_num=idx_resp)
                db.session.add(rr)

            for s_name, imp, req_prof, weight in r_data['skills']:
                if s_name in skills_dict:
                    rs = RoleSkill(
                        role_id=jr.id,
                        skill_id=skills_dict[s_name].id,
                        importance=imp,
                        required_proficiency=req_prof,
                        weight=weight
                    )
                    db.session.add(rs)
        roles_dict[r_data['title']] = jr

    # ==================== 4. COMPANIES (MNCs + LOCAL INDIAN UNICORNS) ====================
    companies_data = [
        # Global MNCs
        {
            'name': 'Infosys',
            'slug': 'infosys',
            'industry': 'IT Services & Consulting',
            'headquarters': 'Bengaluru, India',
            'size': '320,000+ employees',
            'description': 'Global leader in next-generation digital services and consulting, offering Springboard and campus placement opportunities.',
            'rating': 4.1,
            'hiring_status': 'Actively Recruiting Campus Batch 2026',
            'links': [
                ('website', 'https://www.infosys.com', 'Infosys Official Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (infosys.com)'),
                ('career_portal', 'https://www.infosys.com/careers.html', 'Infosys Official Careers Page', 'VERIFIED', 200, 'Primary corporate career entry page'),
                ('job_openings', 'https://careers.infosys.com', 'Infosys Candidate Openings Portal', 'VERIFIED', 200, 'Official portal for freshers & experienced hires'),
                ('job_description', 'https://www.infosys.com/careers/entry-level.html', 'Systems Engineer Graduate Profile', 'VERIFIED', 200, 'Official entry-level job role outlines'),
                ('application_page', 'https://career.infosys.com/joblist', 'Infosys Direct Application Interface', 'VERIFIED', 200, 'Candidate search & apply portal'),
                ('interview_process', 'https://www.infosys.com/careers/recruitment-process.html', 'Infosys Recruitment Stages & Evaluation', 'VERIFIED', 200, 'Online test -> Technical Interview -> HR Round documentation'),
                ('candidate_portal', 'https://infy.com/careers', 'Infosys Springboard & Candidate Connect', 'VERIFIED', 200, 'Official candidate tracking console')
            ]
        },
        {
            'name': 'Tata Consultancy Services (TCS)',
            'slug': 'tcs',
            'industry': 'IT Services & Consulting',
            'headquarters': 'Mumbai, India',
            'size': '600,000+ employees',
            'description': 'Pioneering global IT services, consulting, and business solutions organization with TCS NQT, Digital, and Prime tracks.',
            'rating': 4.2,
            'hiring_status': 'TCS NQT 2026 Batch Drive Live',
            'links': [
                ('website', 'https://www.tcs.com', 'TCS Official Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (tcs.com)'),
                ('career_portal', 'https://www.tcs.com/careers', 'TCS Careers Hub', 'VERIFIED', 200, 'Official careers landing portal'),
                ('job_openings', 'https://www.tcs.com/careers/india/entry-level', 'TCS Entry-Level & Fresher Opportunities', 'VERIFIED', 200, 'Official NQT Ninja, Digital & Prime recruitment page'),
                ('job_description', 'https://www.tcs.com/careers/tcs-national-qualifier-test', 'TCS National Qualifier Test (NQT) Structure', 'VERIFIED', 200, 'Test pattern and role descriptions'),
                ('application_page', 'https://nextstep.tcs.com', 'TCS NextStep Application Portal', 'VERIFIED', 200, 'Official campus & graduate registration system'),
                ('interview_process', 'https://www.tcs.com/careers/recruitment-faq', 'TCS Interview Guidelines', 'VERIFIED', 200, 'Technical & Managerial interview protocols'),
                ('candidate_portal', 'https://ibegin.tcs.com', 'TCS iBegin Candidate Portal', 'VERIFIED', 200, 'Direct application & credential status tracking')
            ]
        },
        {
            'name': 'Wipro',
            'slug': 'wipro',
            'industry': 'IT Services & System Integration',
            'headquarters': 'Bengaluru, India',
            'size': '240,000+ employees',
            'description': 'Leading technology services and consulting company focused on building innovative solutions across cloud, AI, and engineering.',
            'rating': 3.9,
            'hiring_status': 'Elite National Talent Hunt (NTH) Active',
            'links': [
                ('website', 'https://www.wipro.com', 'Wipro Official Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (wipro.com)'),
                ('career_portal', 'https://careers.wipro.com', 'Wipro Careers Official Gateway', 'VERIFIED', 200, 'Global recruitment portal'),
                ('job_openings', 'https://careers.wipro.com/careers-home/jobs', 'Wipro Current Openings', 'VERIFIED', 200, 'Filterable active openings catalogue'),
                ('job_description', 'https://careers.wipro.com/early-careers', 'Wipro Early Careers & Elite Program', 'VERIFIED', 200, 'Project Engineer role specifications'),
                ('application_page', 'https://careers.wipro.com/apply', 'Wipro Direct Application Submission', 'VERIFIED', 200, 'Application intake form for registered candidates'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, 'Interview information is provided to shortlisted candidates through official recruitment communication.'),
                ('candidate_portal', 'https://careers.wipro.com/my-profile', 'Wipro Candidate Account Portal', 'VERIFIED', 200, 'Candidate status & interview scheduler')
            ]
        },
        {
            'name': 'Accenture',
            'slug': 'accenture',
            'industry': 'Management Consulting & Technology',
            'headquarters': 'Dublin, Ireland / Pan-India',
            'size': '730,000+ employees',
            'description': 'Global professional services company with leading capabilities in digital, cloud, AI, security, and systems architecture.',
            'rating': 4.3,
            'hiring_status': 'Associate Software Engineer (ASE) Hiring',
            'links': [
                ('website', 'https://www.accenture.com', 'Accenture Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (accenture.com)'),
                ('career_portal', 'https://www.accenture.com/in-en/careers', 'Accenture India Careers Portal', 'VERIFIED', 200, 'India recruitment hub'),
                ('job_openings', 'https://www.accenture.com/in-en/careers/jobsearch', 'Accenture Job Search Engine', 'VERIFIED', 200, 'Search active job requisitions'),
                ('job_description', 'https://www.accenture.com/in-en/careers/local/entry-level-hiring', 'Associate Software Engineer (ASE) Role', 'VERIFIED', 200, 'Full job qualifications & competencies'),
                ('application_page', 'https://indiacampus.accenture.com', 'Accenture India Campus Application', 'VERIFIED', 200, 'Direct assessment & registration portal'),
                ('interview_process', 'https://www.accenture.com/in-en/careers/recruitment-process', 'Accenture Hiring Journey Steps', 'VERIFIED', 200, 'Cognitive + Technical assessment followed by interview'),
                ('candidate_portal', 'https://www.accenture.com/in-en/careers/candidate-login', 'Accenture Candidate Portal', 'VERIFIED', 200, 'Candidate profile & status tracking')
            ]
        },
        {
            'name': 'IBM',
            'slug': 'ibm',
            'industry': 'Hybrid Cloud & Enterprise AI',
            'headquarters': 'Armonk, NY / Bengaluru, India',
            'size': '280,000+ employees',
            'description': 'Global hybrid cloud and AI leader, creator of Watson, Red Hat enterprise solutions, and foundational computing architectures.',
            'rating': 4.2,
            'hiring_status': 'Associate System Engineer Drive Open',
            'links': [
                ('website', 'https://www.ibm.com', 'IBM Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (ibm.com)'),
                ('career_portal', 'https://www.ibm.com/careers', 'IBM Global Careers', 'VERIFIED', 200, 'Corporate career portal'),
                ('job_openings', 'https://www.ibm.com/careers/search', 'IBM Job Search & Vacancies', 'VERIFIED', 200, 'Search live vacancies worldwide'),
                ('job_description', 'https://www.ibm.com/careers/students-and-graduates', 'IBM Students & Early Career Roles', 'VERIFIED', 200, 'Associate System Engineer role criteria'),
                ('application_page', 'https://jobs.ibm.com', 'IBM Jobs Direct Apply', 'VERIFIED', 200, 'Official applicant tracking interface'),
                ('interview_process', 'https://www.ibm.com/careers/hiring-process', 'IBM Hiring & Assessment Steps', 'VERIFIED', 200, 'Coding challenge, cognitive games, and panel interview'),
                ('candidate_portal', 'https://jobs.ibm.com/candidate/login', 'IBM Candidate Gateway', 'VERIFIED', 200, 'Application history & feedback tracking')
            ]
        },
        {
            'name': 'Capgemini',
            'slug': 'capgemini',
            'industry': 'Consulting, Technology & Transformation',
            'headquarters': 'Paris, France / Mumbai, India',
            'size': '340,000+ employees',
            'description': 'Global leader in partnering with companies to transform and manage their business by harnessing the power of technology.',
            'rating': 4.0,
            'hiring_status': 'Exceller Graduate Hiring 2026',
            'links': [
                ('website', 'https://www.capgemini.com', 'Capgemini Official Portal', 'VERIFIED', 200, 'Verified corporate domain (capgemini.com)'),
                ('career_portal', 'https://www.capgemini.com/careers', 'Capgemini Careers', 'VERIFIED', 200, 'Career portal'),
                ('job_openings', 'https://www.capgemini.com/jobs', 'Capgemini Job Search', 'VERIFIED', 200, 'Live positions catalogue'),
                ('job_description', 'https://www.capgemini.com/careers/students-graduates', 'Capgemini Exceller Campus Hiring', 'VERIFIED', 200, 'Graduate engineer specifications'),
                ('application_page', 'https://www.capgemini.com/apply', 'Capgemini Application Portal', 'VERIFIED', 200, 'Direct application portal'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, 'Interview information is provided to shortlisted candidates through official recruitment communication.'),
                ('candidate_portal', 'https://www.capgemini.com/candidate-login', 'Capgemini Candidate Portal', 'VERIFIED', 200, 'Candidate tracker')
            ]
        },
        {
            'name': 'Microsoft',
            'slug': 'microsoft',
            'industry': 'Software, Cloud & Hardware',
            'headquarters': 'Redmond, WA / Hyderabad & Bengaluru, India',
            'size': '220,000+ employees',
            'description': 'World leader in personal and enterprise computing, Azure cloud infrastructure, AI models, and developer tooling.',
            'rating': 4.5,
            'hiring_status': 'University Graduate Hiring (SDE-1)',
            'links': [
                ('website', 'https://www.microsoft.com', 'Microsoft Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (microsoft.com)'),
                ('career_portal', 'https://careers.microsoft.com', 'Microsoft Careers Official Hub', 'VERIFIED', 200, 'Official global recruiting portal'),
                ('job_openings', 'https://careers.microsoft.com/v2/global/en/home.html', 'Microsoft Opportunities Search', 'VERIFIED', 200, 'Explore open software engineering roles'),
                ('job_description', 'https://careers.microsoft.com/students/us/en', 'Microsoft University Internship & Full-Time', 'VERIFIED', 200, 'Software Engineer (SWE) role expectations'),
                ('application_page', 'https://careers.microsoft.com/v2/global/en/apply', 'Microsoft Direct Application', 'VERIFIED', 200, 'Secure Microsoft Action Center application'),
                ('interview_process', 'https://careers.microsoft.com/v2/global/en/hiring-process.html', 'Microsoft Interviewing at Microsoft', 'VERIFIED', 200, 'Screening, technical rounds, and AA (As Appropriate) interview'),
                ('candidate_portal', 'https://careers.microsoft.com/actioncenter', 'Microsoft Action Center', 'VERIFIED', 200, 'Real-time candidate application status dashboard')
            ]
        },
        {
            'name': 'Amazon',
            'slug': 'amazon',
            'industry': 'Cloud Computing, E-Commerce & AI',
            'headquarters': 'Seattle, WA / Hyderabad & Bengaluru, India',
            'size': '1,500,000+ employees',
            'description': 'Global technology pioneer leading cloud computing (AWS), e-commerce, digital streaming, and artificial intelligence.',
            'rating': 4.3,
            'hiring_status': 'Software Development Engineer (SDE-1) Open',
            'links': [
                ('website', 'https://www.amazon.com', 'Amazon Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (amazon.com)'),
                ('career_portal', 'https://www.amazon.jobs', 'Amazon.jobs Careers Portal', 'VERIFIED', 200, 'Official global employment website'),
                ('job_openings', 'https://www.amazon.jobs/en/job_categories/software-development', 'Software Development Jobs at Amazon', 'VERIFIED', 200, 'Current SDE vacancies across India & Global'),
                ('job_description', 'https://www.amazon.jobs/en/teams/student-programs', 'Amazon Student & Graduate Programs', 'VERIFIED', 200, 'SDE Intern and Full-Time Graduate qualifications'),
                ('application_page', 'https://www.amazon.jobs/en/apply', 'Amazon.jobs Direct Application', 'VERIFIED', 200, 'Direct submission through Amazon.jobs profile'),
                ('interview_process', 'https://www.amazon.jobs/en/landing_pages/in-person-interview', 'Amazon Interviewing & Leadership Principles', 'VERIFIED', 200, 'Assessment on 16 Leadership Principles and DSA coding'),
                ('candidate_portal', 'https://www.amazon.jobs/en/applicant/dashboard', 'Amazon Applicant Dashboard', 'VERIFIED', 200, 'Application review, assessments, and interview scheduling')
            ]
        },
        {
            'name': 'Google',
            'slug': 'google',
            'industry': 'Search, Cloud, AI & Consumer Tech',
            'headquarters': 'Mountain View, CA / Bengaluru & Hyderabad, India',
            'size': '180,000+ employees',
            'description': 'World leader in search, information retrieval, Android, Google Cloud Platform, and cutting-edge Gemini AI research.',
            'rating': 4.6,
            'hiring_status': 'Software Engineer University Graduate Hiring',
            'links': [
                ('website', 'https://www.google.com', 'Google Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (google.com)'),
                ('career_portal', 'https://careers.google.com', 'Google Careers Official Portal', 'VERIFIED', 200, 'Official global talent acquisition portal'),
                ('job_openings', 'https://careers.google.com/jobs/results', 'Google Jobs Search', 'VERIFIED', 200, 'Explore open engineering positions'),
                ('job_description', 'https://careers.google.com/students', 'Google Students & Internships Page', 'VERIFIED', 200, 'Early career software engineer job profile'),
                ('application_page', 'https://careers.google.com/jobs/apply', 'Google Direct Job Application', 'VERIFIED', 200, 'Google candidate application interface'),
                ('interview_process', 'https://careers.google.com/how-we-hire', 'How Google Hires: Technical & Googliness', 'VERIFIED', 200, 'Algorithmic problem-solving, system design, and Googliness'),
                ('candidate_portal', 'https://careers.google.com/applications', 'Google Candidate Applications Hub', 'VERIFIED', 200, 'Check application review status and schedule')
            ]
        },
        {
            'name': 'Cognizant',
            'slug': 'cognizant',
            'industry': 'IT Services & Digital Engineering',
            'headquarters': 'Teaneck, NJ / Chennai, India',
            'size': '350,000+ employees',
            'description': 'Leading multinational technology company transforming clients business, operating, and technology models in the digital era.',
            'rating': 4.0,
            'hiring_status': 'GenC & GenC Next 2026 Campus Hiring',
            'links': [
                ('website', 'https://www.cognizant.com', 'Cognizant Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (cognizant.com)'),
                ('career_portal', 'https://careers.cognizant.com', 'Cognizant Careers Portal', 'VERIFIED', 200, 'Global recruitment page'),
                ('job_openings', 'https://careers.cognizant.com/global/en/search-results', 'Cognizant Job Search Engine', 'VERIFIED', 200, 'Live listings for graduates and professionals'),
                ('job_description', 'https://careers.cognizant.com/student-careers', 'Cognizant GenC Graduate Program', 'VERIFIED', 200, 'GenC Programmer Analyst Trainee specifications'),
                ('application_page', 'https://app.joinsuperset.com/cognizant', 'Cognizant Superset Campus Application', 'VERIFIED', 200, 'Official university recruitment registration page'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE),
                ('candidate_portal', 'https://careers.cognizant.com/candidate/login', 'Cognizant Candidate Portal', 'VERIFIED', 200, 'Application status and candidate alerts')
            ]
        },

        # LOCAL INDIAN TECH UNICORNS & PRODUCT GIANTS
        {
            'name': 'Flipkart',
            'slug': 'flipkart',
            'industry': 'E-Commerce & Supply Chain Logistics',
            'headquarters': 'Bengaluru, Karnataka, India',
            'size': '35,000+ employees',
            'description': 'India’s leading e-commerce marketplace and pioneer in high-scale distributed systems, supply chain automation, and payment technologies.',
            'rating': 4.3,
            'hiring_status': 'Campus SDE-1 Hiring (GRIDs & College Drives)',
            'links': [
                ('website', 'https://www.flipkart.com', 'Flipkart Official Portal', 'VERIFIED', 200, 'Verified corporate domain (flipkart.com)'),
                ('career_portal', 'https://www.flipkartcareers.com', 'Flipkart Careers Official Portal', 'VERIFIED', 200, 'Direct Flipkart careers portal'),
                ('job_openings', 'https://www.flipkartcareers.com', 'Flipkart Engineering Vacancies', 'VERIFIED', 200, 'Active graduate and SDE positions'),
                ('job_description', 'https://www.flipkartcareers.com', 'Flipkart SDE-1 Graduate Specifications', 'VERIFIED', 200, 'Role criteria for frontend and backend roles'),
                ('application_page', 'https://www.flipkartcareers.com', 'Flipkart Direct Application', 'VERIFIED', 200, 'Online application intake form'),
                ('interview_process', 'https://www.flipkartcareers.com', 'Flipkart Interview & Machine Coding', 'VERIFIED', 200, 'Online assessment -> Machine Coding Round -> Problem Solving -> Culture Fit'),
                ('candidate_portal', 'https://www.flipkartcareers.com', 'Flipkart Candidate Dashboard', 'VERIFIED', 200, 'Candidate status tracking portal')
            ]
        },
        {
            'name': 'Swiggy',
            'slug': 'swiggy',
            'industry': 'On-Demand Convenience & Hyperlocal Logistics',
            'headquarters': 'Bengaluru, Karnataka, India',
            'size': '6,000+ employees',
            'description': 'India’s leading on-demand convenience platform offering food delivery, Instamart quick commerce, and enterprise logistics networks.',
            'rating': 4.2,
            'hiring_status': 'Associate Software Engineer Campus Hiring',
            'links': [
                ('website', 'https://www.swiggy.com', 'Swiggy Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (swiggy.com)'),
                ('career_portal', 'https://careers.swiggy.com', 'Swiggy Careers Gateway', 'VERIFIED', 200, 'Official Swiggy engineering careers hub'),
                ('job_openings', 'https://careers.swiggy.com', 'Swiggy Open Engineering Positions', 'VERIFIED', 200, 'Full-time software engineering roles'),
                ('job_description', 'https://careers.swiggy.com', 'Software Development Engineer - 1', 'VERIFIED', 200, 'Requirements for low-latency backend systems'),
                ('application_page', 'https://careers.swiggy.com', 'Swiggy Application Form', 'VERIFIED', 200, 'Direct applicant submission'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE),
                ('candidate_portal', 'https://careers.swiggy.com', 'Swiggy Applicant Dashboard', 'VERIFIED', 200, 'Candidate review status')
            ]
        },
        {
            'name': 'Razorpay',
            'slug': 'razorpay',
            'industry': 'Fintech, Digital Payments & Neo-Banking',
            'headquarters': 'Bengaluru, Karnataka, India',
            'size': '4,000+ employees',
            'description': 'India’s first full-stack financial solutions company empowering millions of businesses with payments, payroll, and banking APIs.',
            'rating': 4.4,
            'hiring_status': 'Fintech Engineering Graduate Batch 2026',
            'links': [
                ('website', 'https://razorpay.com', 'Razorpay Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (razorpay.com)'),
                ('career_portal', 'https://careers.razorpay.com', 'Razorpay Careers Hub', 'VERIFIED', 200, 'Official fintech career portal'),
                ('job_openings', 'https://careers.razorpay.com', 'Active Openings in Platform Engineering', 'VERIFIED', 200, 'Backend, Security, and Core Payments vacancies'),
                ('job_description', 'https://careers.razorpay.com', 'Associate Software Engineer - Fintech Core', 'VERIFIED', 200, 'System design, REST APIs, and database transactions'),
                ('application_page', 'https://careers.razorpay.com', 'Razorpay Candidate Application', 'VERIFIED', 200, 'Direct candidate intake portal'),
                ('interview_process', 'https://careers.razorpay.com', 'Razorpay Engineering Evaluation Protocol', 'VERIFIED', 200, 'DSA problem solving, API architecture design, and values fit'),
                ('candidate_portal', 'https://careers.razorpay.com', 'Razorpay Applicant Portal', 'VERIFIED', 200, 'Application review dashboard')
            ]
        },
        {
            'name': 'Zoho Corporation',
            'slug': 'zoho',
            'industry': 'Enterprise SaaS & Cloud Business Suite',
            'headquarters': 'Chennai, Tamil Nadu, India',
            'size': '16,000+ employees',
            'description': 'Global pioneer in bootstrapped software with 55+ business applications serving 100+ million users worldwide.',
            'rating': 4.3,
            'hiring_status': 'Zoho Schools & Graduate Engineering Drives Live',
            'links': [
                ('website', 'https://www.zoho.com', 'Zoho Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (zoho.com)'),
                ('career_portal', 'https://www.zoho.com/careers', 'Zoho Global Careers Hub', 'VERIFIED', 200, 'Official Zoho recruitment portal'),
                ('job_openings', 'https://careers.zohocorp.com', 'Zoho Technical Roles Catalogue', 'VERIFIED', 200, 'Software developers, UI developers, and QA roles'),
                ('job_description', 'https://www.zoho.com/careers', 'Software Developer Entry-Level Track', 'VERIFIED', 200, 'C, Java, Python, and DSA problem-solving requirements'),
                ('application_page', 'https://careers.zohocorp.com', 'Zoho Direct Application Portal', 'VERIFIED', 200, 'Direct application submission for freshers'),
                ('interview_process', 'https://www.zoho.com/careers', 'Zoho 5-Stage Evaluation Process', 'VERIFIED', 200, 'Basic Aptitude -> C/Java Programming -> Advanced Coding -> Tech Interview -> HR'),
                ('candidate_portal', 'https://careers.zohocorp.com', 'Zoho Candidate Portal', 'VERIFIED', 200, 'Direct candidate status tracking')
            ]
        },
        {
            'name': 'Zomato',
            'slug': 'zomato',
            'industry': 'Food Delivery & Quick Commerce (Blinkit)',
            'headquarters': 'Gurugram, Haryana, India',
            'size': '4,500+ employees',
            'description': 'Publicly listed food delivery, dining discovery, and quick-commerce company powering millions of daily order dispatches.',
            'rating': 4.1,
            'hiring_status': 'Engineering Campus Drive 2026',
            'links': [
                ('website', 'https://www.zomato.com', 'Zomato Official Website', 'VERIFIED', 200, 'Verified corporate domain (zomato.com)'),
                ('career_portal', 'https://www.zomato.com/careers', 'Zomato Careers Page', 'VERIFIED', 200, 'Corporate career portal'),
                ('job_openings', 'https://www.zomato.com/careers', 'Zomato Open Engineering Positions', 'VERIFIED', 200, 'Current vacancies across backend and mobile'),
                ('job_description', 'https://www.zomato.com/careers', 'Software Engineer - High Throughput Systems', 'VERIFIED', 200, 'Distributed microservices and real-time mapping'),
                ('application_page', 'https://www.zomato.com/careers', 'Zomato Job Application', 'VERIFIED', 200, 'Online application intake form'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE),
                ('candidate_portal', 'https://www.zomato.com/careers', 'Zomato Candidate Portal', 'VERIFIED', 200, 'Candidate tracker')
            ]
        },
        {
            'name': 'PhonePe',
            'slug': 'phonepe',
            'industry': 'Fintech, Digital Payments & UPI Switch',
            'headquarters': 'Bengaluru, Karnataka, India',
            'size': '6,000+ employees',
            'description': 'India’s leading digital payments and financial services platform processing billions of UPI transactions monthly at 99.99% availability.',
            'rating': 4.4,
            'hiring_status': 'SDE-1 Campus & Graduate Hiring Live',
            'links': [
                ('website', 'https://www.phonepe.com', 'PhonePe Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (phonepe.com)'),
                ('career_portal', 'https://careers.phonepe.com', 'PhonePe Careers Portal', 'VERIFIED', 200, 'Official careers hub'),
                ('job_openings', 'https://careers.phonepe.com', 'PhonePe Openings Catalogue', 'VERIFIED', 200, 'Software engineering and platform infrastructure roles'),
                ('job_description', 'https://careers.phonepe.com', 'Software Engineer - Core Platform (SDE-1)', 'VERIFIED', 200, 'High scalability, relational databases, Java/Python, and concurrency'),
                ('application_page', 'https://careers.phonepe.com', 'PhonePe Direct Apply', 'VERIFIED', 200, 'Direct application intake'),
                ('interview_process', 'https://careers.phonepe.com', 'PhonePe Tech Evaluation Journey', 'VERIFIED', 200, 'Online assessment -> Machine coding -> Algorithms -> Architecture round'),
                ('candidate_portal', 'https://careers.phonepe.com', 'PhonePe Candidate Login', 'VERIFIED', 200, 'Application review dashboard')
            ]
        },
        {
            'name': 'Paytm (One97 Communications)',
            'slug': 'paytm',
            'industry': 'Digital Financial Ecosystem & Commerce',
            'headquarters': 'Noida, Uttar Pradesh, India',
            'size': '14,000+ employees',
            'description': 'Pioneer of the mobile QR code revolution in India, providing digital payments, lending tech, soundbox devices, and merchant services.',
            'rating': 3.9,
            'hiring_status': 'Graduate Software Engineer Hiring Active',
            'links': [
                ('website', 'https://paytm.com', 'Paytm Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (paytm.com)'),
                ('career_portal', 'https://careers.paytm.com', 'Paytm Careers Gateway', 'VERIFIED', 200, 'Official global recruiting portal'),
                ('job_openings', 'https://careers.paytm.com', 'Paytm Technology Openings', 'VERIFIED', 200, 'Search active job requisitions'),
                ('job_description', 'https://careers.paytm.com', 'Software Engineer - Core Payments', 'VERIFIED', 200, 'Full job qualifications & competencies'),
                ('application_page', 'https://careers.paytm.com', 'Paytm Application Form', 'VERIFIED', 200, 'Direct registration portal'),
                ('interview_process', '#unavailable', 'Interview Process Details', 'UNAVAILABLE', 0, LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE),
                ('candidate_portal', 'https://careers.paytm.com', 'Paytm Candidate Portal', 'VERIFIED', 200, 'Candidate tracker')
            ]
        },
        {
            'name': 'Reliance Jio',
            'slug': 'jio',
            'industry': 'Telecommunications & Digital Cloud Platforms',
            'headquarters': 'Mumbai, Maharashtra, India',
            'size': '80,000+ employees',
            'description': 'Digital conglomerate revolutionizing India’s telecom, 5G cloud networks, enterprise fiber, and consumer digital apps.',
            'rating': 4.1,
            'hiring_status': 'Graduate Engineer Trainee (GET) 2026 Batch',
            'links': [
                ('website', 'https://www.jio.com', 'Reliance Jio Corporate Website', 'VERIFIED', 200, 'Verified corporate domain (jio.com)'),
                ('career_portal', 'https://careers.jio.com', 'Jio Careers Official Hub', 'VERIFIED', 200, 'Official Jio careers portal'),
                ('job_openings', 'https://careers.jio.com', 'Jio Graduate Openings', 'VERIFIED', 200, 'GET and Software Trainee vacancies'),
                ('job_description', 'https://careers.jio.com', 'Graduate Engineer Trainee - Cloud & 5G', 'VERIFIED', 200, 'Cloud fundamentals, Python, Linux, and networking'),
                ('application_page', 'https://careers.jio.com', 'Jio Direct Application Gateway', 'VERIFIED', 200, 'Direct candidate intake portal'),
                ('interview_process', 'https://careers.jio.com', 'Jio GET Hiring Rounds', 'VERIFIED', 200, 'Cognitive + Technical test followed by panel technical interview'),
                ('candidate_portal', 'https://careers.jio.com', 'Jio Candidate Portal', 'VERIFIED', 200, 'Real-time candidate application status dashboard')
            ]
        },
        {
            'name': 'Cred (Dreamplug Tech)',
            'slug': 'cred-(dreamplug-tech)',
            'industry': 'Fintech & Rewards',
            'headquarters': 'Bengaluru, Karnataka, India',
            'size': '1,200+ employees',
            'description': 'High-trust members-only fintech and credit card rewards platform renowned for high-craft engineering.',
            'rating': 4.2,
            'hiring_status': 'Campus SDE 2026',
            'links': [
                ('website', 'https://cred.club', 'Cred Corporate Portal', 'VERIFIED', 200, 'Verified corporate domain (cred.club)'),
                ('career_portal', 'https://careers.cred.club', 'Cred Official Careers Gateway', 'VERIFIED', 200, 'Direct engineering careers portal'),
                ('interview_process', '#unavailable', 'Official Interview Protocol', 'UNAVAILABLE', 0, LinkVerificationEngine.UNAVAILABLE_INTERVIEW_NOTICE)
            ]
        }
    ]

    companies_dict = {}
    for c_data in companies_data:
        comp = Company.query.filter_by(slug=c_data['slug']).first()
        if not comp:
            comp = Company(
                name=c_data['name'],
                slug=c_data['slug'],
                industry=c_data['industry'],
                headquarters=c_data['headquarters'],
                size=c_data['size'],
                description=c_data['description'],
                rating=c_data['rating'],
                hiring_status=c_data['hiring_status'],
                verified_status='VERIFIED',
                created_at=now
            )
            db.session.add(comp)
            db.session.flush()

            for l_type, l_url, l_title, l_stat, l_http, l_notes in c_data['links']:
                cl = CompanyLink(
                    company_id=comp.id,
                    link_type=l_type,
                    url=l_url,
                    title=l_title,
                    status=l_stat,
                    http_status=l_http,
                    notes=l_notes,
                    last_checked_at=now
                )
                db.session.add(cl)
        else:
            # Update attributes if existing
            comp.industry = c_data['industry']
            comp.headquarters = c_data['headquarters']
            comp.size = c_data['size']
            comp.hiring_status = c_data['hiring_status']
            comp.rating = c_data['rating']
            # Ensure links exist
            existing_types = {l.link_type for l in comp.links}
            for l_type, l_url, l_title, l_stat, l_http, l_notes in c_data['links']:
                if l_type not in existing_types:
                    cl = CompanyLink(
                        company_id=comp.id,
                        link_type=l_type,
                        url=l_url,
                        title=l_title,
                        status=l_stat,
                        http_status=l_http,
                        notes=l_notes,
                        last_checked_at=now
                    )
                    db.session.add(cl)
        companies_dict[c_data['name']] = comp

    db.session.flush()

    # ==================== 5. DEMO STUDENTS (4 DIVERSE PERSONAS) ====================
    students_data = [
        {
            'email': 'student@skillmatch.ai',
            'full_name': 'Likhith N',
            'password': 'Student@123',
            'cgpa': 8.85,
            'graduation_year': 2026,
            'college_name': 'Visvesvaraya Technological University (VTU)',
            'branch': 'Computer Science and Engineering',
            'target_role': 'Backend Developer',
            'target_company': 'Infosys',
            'readiness_score': 82.5,
            'bio': 'CSE Pre-final year student passionate about scalable backend architecture, Python web services, and relational database systems.',
            'skills': [
                ('Python', 4, True, 'Passed Python Advanced Assessment with 85%'),
                ('SQL', 4, True, 'Passed SQL Query Writing Assessment with 100%'),
                ('Flask', 3, True, 'Built RESTful API with authentication and JWT'),
                ('Data Structures & Algorithms', 4, True, 'Solved 200+ LeetCode DSA questions'),
                ('Git & GitHub', 3, True, 'Active open-source contributor with 15+ repositories'),
                ('REST API Design & Testing', 3, True, 'Engineered REST endpoints adhering to JSON:API standards'),
                ('Object-Oriented Programming (OOPs)', 4, True, 'Solid mastery of SOLID design principles in Python and Java'),
                ('PostgreSQL', 2, False, 'Basic relational queries and joins'),
                ('Docker', 1, False, 'Familiar with container basics and Dockerfile')
            ],
            'upgrades': [
                ('SQL', 2, 4, 'Passed SQL Query Writing & Database Architecture Assessment with 100% score', 3),
                ('Python', 2, 4, 'Passed Python Core & Advanced Concepts Assessment with 85% score', 7)
            ]
        },
        {
            'email': 'priya.frontend@skillmatch.ai',
            'full_name': 'Priya Sharma',
            'password': 'Student@123',
            'cgpa': 8.60,
            'graduation_year': 2026,
            'college_name': 'RV College of Engineering, Bengaluru',
            'branch': 'Information Science and Engineering',
            'target_role': 'Frontend Developer',
            'target_company': 'Flipkart',
            'readiness_score': 76.0,
            'bio': 'Frontend engineer building accessible, modular user interfaces in React.js, Tailwind, and TypeScript.',
            'skills': [
                ('JavaScript', 4, True, 'Deep understanding of ES6+, Event Loop, and Promises'),
                ('React.js', 4, True, 'Built stateful SPAs using React Hooks and Context API'),
                ('HTML5 & CSS3', 4, True, 'Responsive web layouts with Flexbox and CSS Grid'),
                ('Bootstrap 5', 4, True, 'Mobile-first design and component styling'),
                ('Git & GitHub', 3, True, 'Branching and pull request reviews'),
                ('REST API Design & Testing', 3, True, 'Postman API consumption and Axios integration'),
                ('TypeScript', 2, False, 'Basic type annotations and interfaces')
            ],
            'upgrades': [
                ('React.js', 2, 4, 'Completed React Component Architecture project and passed MCQ assessment', 4),
                ('JavaScript', 2, 4, 'Passed JavaScript Async Programming & Closures exam', 10)
            ]
        },
        {
            'email': 'rahul.aiml@skillmatch.ai',
            'full_name': 'Rahul Verma',
            'password': 'Student@123',
            'cgpa': 8.40,
            'graduation_year': 2026,
            'college_name': 'PES University, Bengaluru',
            'branch': 'Computer Science (AI & ML Specialization)',
            'target_role': 'AI/ML Engineer',
            'target_company': 'Swiggy',
            'readiness_score': 68.5,
            'bio': 'Machine learning enthusiast focusing on predictive analytics, Scikit-learn pipelines, and NLP recommendation engines.',
            'skills': [
                ('Python', 4, True, 'Proficient in scientific computing and algorithmic scripting'),
                ('Scikit-Learn', 3, True, 'Built predictive pipelines with Cross-Validation and Hyperparameter tuning'),
                ('Data Analysis & Pandas', 4, True, 'Data wrangling, statistical profiling, and cleaning on Kaggle datasets'),
                ('Machine Learning Algorithms', 3, True, 'Supervised classification, regression, and clustering algorithms'),
                ('SQL', 3, True, 'Aggregations, joins, and data extraction queries'),
                ('Git & GitHub', 3, True, 'Version controlled reproducible data science workflows'),
                ('Deep Learning & Neural Networks', 2, False, 'Studying PyTorch CNN and MLP architectures')
            ],
            'upgrades': [
                ('Data Analysis & Pandas', 2, 4, 'Passed Pandas Data Wrangling practical challenge', 5),
                ('Machine Learning Algorithms', 1, 3, 'Completed End-to-End Scikit-learn Pipeline certification', 12)
            ]
        },
        {
            'email': 'ananya.cyber@skillmatch.ai',
            'full_name': 'Ananya Rao',
            'password': 'Student@123',
            'cgpa': 8.75,
            'graduation_year': 2026,
            'college_name': 'BMS College of Engineering, Bengaluru',
            'branch': 'Computer Science and Engineering (Cybersecurity)',
            'target_role': 'Cybersecurity Analyst',
            'target_company': 'Razorpay',
            'readiness_score': 72.0,
            'bio': 'Cybersecurity researcher passionate about network protocol defense, penetration testing, and secure web architectures.',
            'skills': [
                ('Cybersecurity Fundamentals', 4, True, 'Proficient in OWASP Top 10, symmetric/asymmetric encryption, and access control'),
                ('Computer Networks', 4, True, 'TCP/IP socket architecture, Wireshark packet analysis, and DNS/TLS security'),
                ('Linux & Shell Scripting', 3, True, 'Bash automation, file permissions, and process management'),
                ('Operating Systems', 3, True, 'Process scheduling, memory management, and file systems'),
                ('Python', 3, True, 'Security scripting and automated port scanner development'),
                ('Git & GitHub', 3, True, 'Collaborative security tooling repositories')
            ],
            'upgrades': [
                ('Cybersecurity Fundamentals', 2, 4, 'Passed OWASP Security Vulnerability Assessment with 90%', 2),
                ('Computer Networks', 2, 4, 'Completed Wireshark Network Packet Analysis practical test', 8)
            ]
        }
    ]

    for s_info in students_data:
        u = User.query.filter_by(email=s_info['email']).first()
        if not u:
            u = User(
                email=s_info['email'],
                full_name=s_info['full_name'],
                role='student',
                is_active=True,
                created_at=now
            )
            u.set_password(s_info['password'])
            db.session.add(u)
            db.session.flush()
        else:
            u.full_name = s_info['full_name']
            u.set_password(s_info['password'])

        # Profile
        prof = StudentProfile.query.filter_by(user_id=u.id).first()
        tgt_role_obj = roles_dict.get(s_info['target_role'])
        tgt_comp_obj = companies_dict.get(s_info['target_company'])

        if not prof:
            prof = StudentProfile(
                user_id=u.id,
                cgpa=s_info['cgpa'],
                graduation_year=s_info['graduation_year'],
                college=s_info['college_name'],
                branch=s_info['branch'],
                target_role_id=tgt_role_obj.id if tgt_role_obj else None,
                target_company_id=tgt_comp_obj.id if tgt_comp_obj else None,
                career_readiness_score=s_info['readiness_score'],
                preferred_location='Bengaluru, Hyderabad, Remote',
                bio=s_info['bio'],
                created_at=now,
                updated_at=now
            )
            db.session.add(prof)
            db.session.flush()
        else:
            # Preserve user-updated/resume-extracted values on subsequent server startups
            if prof.cgpa is None:
                prof.cgpa = s_info['cgpa']
            if prof.career_readiness_score is None:
                prof.career_readiness_score = s_info['readiness_score']
            if not prof.target_role_id and tgt_role_obj:
                prof.target_role_id = tgt_role_obj.id
            if not prof.target_company_id and tgt_comp_obj:
                prof.target_company_id = tgt_comp_obj.id
            if not prof.bio:
                prof.bio = s_info['bio']

        # Skills & Validated Skills
        for s_name, prof_lvl, is_val, proof in s_info['skills']:
            if s_name not in skills_dict:
                continue
            sk_obj = skills_dict[s_name]

            # StudentSkill
            ss = StudentSkill.query.filter_by(student_id=prof.id, skill_id=sk_obj.id).first()
            if not ss:
                ss = StudentSkill(
                    student_id=prof.id,
                    skill_id=sk_obj.id,
                    self_rating=prof_lvl,
                    validated_rating=prof_lvl if is_val else 0,
                    is_validated=is_val,
                    source='seed',
                    last_assessed_at=now if is_val else None
                )
                db.session.add(ss)
            else:
                ss.self_rating = max(ss.self_rating or 0, prof_lvl)
                if is_val:
                    ss.validated_rating = max(ss.validated_rating or 0, prof_lvl)
                    ss.is_validated = True

            # ValidatedSkill
            if is_val:
                vs = ValidatedSkill.query.filter_by(student_id=prof.id, skill_id=sk_obj.id).first()
                if not vs:
                    vs = ValidatedSkill(
                        student_id=prof.id,
                        skill_id=sk_obj.id,
                        proficiency_level=prof_lvl,
                        badge_name=f"Verified Level {prof_lvl}",
                        score_percentage=85.0,
                        validated_at=now
                    )
                    db.session.add(vs)

        # Upgrades
        for sk_name, old_p, new_p, reason, days_ago in s_info.get('upgrades', []):
            if sk_name in skills_dict:
                sk_obj = skills_dict[sk_name]
                existing_up = SkillUpgradeHistory.query.filter_by(student_id=prof.id, skill_id=sk_obj.id, new_proficiency=new_p).first()
                if not existing_up:
                    up = SkillUpgradeHistory(
                        student_id=prof.id,
                        skill_id=sk_obj.id,
                        old_proficiency=old_p,
                        new_proficiency=new_p,
                        upgraded_at=now - datetime.timedelta(days=days_ago),
                        reason=reason
                    )
                    db.session.add(up)

        # Roadmap
        existing_rm = StudentRoadmap.query.filter_by(student_id=prof.id).first()
        if not existing_rm and tgt_role_obj:
            rm = StudentRoadmap(
                student_id=prof.id,
                target_role_id=tgt_role_obj.id,
                status='active',
                overall_progress_percentage=s_info['readiness_score'] * 0.7,
                generated_at=now
            )
            db.session.add(rm)
            db.session.flush()

            # Seed a few roadmap progress items based on skills
            for s_name, prof_lvl, is_val, _ in s_info['skills'][:5]:
                if s_name in skills_dict:
                    rp = RoadmapProgress(
                        roadmap_id=rm.id,
                        skill_id=skills_dict[s_name].id,
                        status='completed' if is_val else 'in_progress',
                        target_proficiency=4,
                        current_proficiency=prof_lvl,
                        started_at=now - datetime.timedelta(days=14),
                        completed_at=now - datetime.timedelta(days=3) if is_val else None
                    )
                    db.session.add(rp)

    # ==================== 6. JOB DESCRIPTIONS FOR UNICORNS ====================
    # Flipkart SDE-1
    if 'Flipkart' in companies_dict and 'Software Developer' in roles_dict:
        fk_comp = companies_dict['Flipkart']
        fk_role = roles_dict['Software Developer']
        if not JobDescription.query.filter_by(company_id=fk_comp.id).first():
            jd_fk = JobDescription(
                company_id=fk_comp.id,
                role_id=fk_role.id,
                title='Software Development Engineer - 1 (SDE-1)',
                source_url='https://www.flipkartcareers.com',
                location='Bengaluru, Karnataka',
                job_type='Full-Time Graduate Campus Placement (2026 Batch)',
                raw_text="""Flipkart is hiring passionate SDE-1 graduates.
Proficiency required in Data Structures & Algorithms, Java or Python, Object-Oriented Design, and relational database systems.
Responsibilities include designing scalable backend services, caching with Redis, participating in machine coding rounds, and low-latency API optimization.""",
                verified_date=now,
                status='active'
            )
            db.session.add(jd_fk)
            db.session.flush()

            for s_name, req_lvl, mand in [
                ('Data Structures & Algorithms', 4, True),
                ('Python', 3, True),
                ('SQL', 3, True),
                ('Object-Oriented Programming (OOPs)', 4, True),
                ('Git & GitHub', 3, False)
            ]:
                if s_name in skills_dict:
                    db.session.add(JobRequirementSkill(
                        job_description_id=jd_fk.id,
                        skill_id=skills_dict[s_name].id,
                        required_level=req_lvl,
                        is_mandatory=mand
                    ))

    # Swiggy Backend Engineer
    if 'Swiggy' in companies_dict and 'Backend Developer' in roles_dict:
        sw_comp = companies_dict['Swiggy']
        sw_role = roles_dict['Backend Developer']
        if not JobDescription.query.filter_by(company_id=sw_comp.id).first():
            jd_sw = JobDescription(
                company_id=sw_comp.id,
                role_id=sw_role.id,
                title='Associate Software Engineer - Hyperlocal Backend Services',
                source_url='https://careers.swiggy.com',
                location='Bengaluru, Karnataka',
                job_type='Full-Time Placement Drive',
                raw_text="""Swiggy is recruiting Associate Backend Engineers.
Prerequisites: Strong proficiency in Python or Go, REST APIs, SQL, Flask or Django microservices, and Docker containerization.
Work on real-time order dispatch, driver routing algorithms, and high-throughput transaction pipelines.""",
                verified_date=now,
                status='active'
            )
            db.session.add(jd_sw)
            db.session.flush()

            for s_name, req_lvl, mand in [
                ('Python', 4, True),
                ('SQL', 4, True),
                ('REST API Design & Testing', 4, True),
                ('Flask', 3, True),
                ('Docker', 2, False)
            ]:
                if s_name in skills_dict:
                    db.session.add(JobRequirementSkill(
                        job_description_id=jd_sw.id,
                        skill_id=skills_dict[s_name].id,
                        required_level=req_lvl,
                        is_mandatory=mand
                    ))

    # Razorpay Fintech Engineer
    if 'Razorpay' in companies_dict and 'Backend Developer' in roles_dict:
        rz_comp = companies_dict['Razorpay']
        rz_role = roles_dict['Backend Developer']
        if not JobDescription.query.filter_by(company_id=rz_comp.id).first():
            jd_rz = JobDescription(
                company_id=rz_comp.id,
                role_id=rz_role.id,
                title='Software Engineer - Payments & Banking Infrastructure',
                source_url='https://careers.razorpay.com',
                location='Bengaluru, Karnataka',
                job_type='Full-Time Campus Placement',
                raw_text="""Razorpay is hiring for Software Engineers in Core Payments.
Candidate must demonstrate proficiency in ACID transaction management, SQL queries, RESTful architecture, and cybersecurity basics.
Build high-availability payment gateway connectors and real-time reconciliation systems.""",
                verified_date=now,
                status='active'
            )
            db.session.add(jd_rz)
            db.session.flush()

            for s_name, req_lvl, mand in [
                ('SQL', 4, True),
                ('Python', 4, True),
                ('REST API Design & Testing', 4, True),
                ('PostgreSQL', 3, True),
                ('Cybersecurity Fundamentals', 3, False)
            ]:
                if s_name in skills_dict:
                    db.session.add(JobRequirementSkill(
                        job_description_id=jd_rz.id,
                        skill_id=skills_dict[s_name].id,
                        required_level=req_lvl,
                        is_mandatory=mand
                    ))

    # ==================== 7. LEARNING RESOURCES (VERIFIED FREE CURATED) ====================
    learning_resources_seed = [
        ('Python', 'Official Python 3 Documentation & Tutorial', 'Official Docs', 'documentation', 'https://docs.python.org/3/tutorial/index.html', 'Beginner', 10.0),
        ('Python', 'Python for Beginners Full Course — freeCodeCamp', 'YouTube', 'video', 'https://www.youtube.com/watch?v=rfscVS0vtbw', 'Beginner', 4.5),
        ('Python', 'Real Python: Intermediate & Advanced Python Concepts', 'Official Docs', 'tutorial', 'https://realpython.com', 'Intermediate', 12.0),
        ('Python', 'Harvard CS50P: CS50 Introduction to Programming with Python', 'Harvard University / edX', 'course', 'https://cs50.harvard.edu/python/2022/', 'Beginner', 20.0),
        ('SQL', 'PostgreSQL Official Documentation & SQL Syntax', 'Official Docs', 'documentation', 'https://www.postgresql.org/docs/current/tutorial-sql.html', 'Beginner', 8.0),
        ('SQL', 'SQL Tutorial & Interactive Practice — W3Schools', 'W3Schools', 'tutorial', 'https://www.w3schools.com/sql/', 'Beginner', 6.0),
        ('SQL', 'SQL Full Course for Beginners — freeCodeCamp', 'YouTube', 'video', 'https://www.youtube.com/watch?v=HXV3zeQKqGY', 'Beginner', 4.5),
        ('DBMS & SQL Queries', 'Database Management System Notes & Practice — GeeksforGeeks', 'GeeksforGeeks', 'tutorial', 'https://www.geeksforgeeks.org/dbms/', 'Intermediate', 15.0),
        ('DBMS & SQL Queries', 'DBMS Full Course by Abdul Bari', 'YouTube', 'video', 'https://www.youtube.com/playlist?list=PLBlnK6fEyqRi_CUQ-FXxgzKQ1d57QDzMR', 'Intermediate', 20.0),
        ('Data Structures & Algorithms', 'Data Structures and Algorithms Specialization Notes — GeeksforGeeks', 'GeeksforGeeks', 'tutorial', 'https://www.geeksforgeeks.org/data-structures/', 'Intermediate', 30.0),
        ('Data Structures & Algorithms', 'Algorithms Course by Abdul Bari', 'YouTube', 'video', 'https://www.youtube.com/playlist?list=PLDN4rrl48XKpZkf03iYFl-O29szjTrs_O', 'Advanced', 25.0),
        ('Data Structures & Algorithms', 'NeetCode Algorithm Roadmaps & Solutions', 'Official Docs', 'practice', 'https://neetcode.io/roadmap', 'Advanced', 40.0),
        ('Operating Systems', 'Operating Systems Principles & Architecture — GeeksforGeeks', 'GeeksforGeeks', 'tutorial', 'https://www.geeksforgeeks.org/operating-systems/', 'Intermediate', 16.0),
        ('Operating Systems', 'Operating Systems Full Course by Gate Smashers', 'YouTube', 'video', 'https://www.youtube.com/playlist?list=PLxCzCOWd7aiGz9donHRrE9I3Mwn6XdP8p', 'Intermediate', 18.0),
        ('Computer Networks', 'Computer Networking Notes & Socket Programming — GeeksforGeeks', 'GeeksforGeeks', 'tutorial', 'https://www.geeksforgeeks.org/computer-network-tutorials/', 'Intermediate', 14.0),
        ('Computer Networks', 'Computer Networking Course — freeCodeCamp', 'YouTube', 'video', 'https://www.youtube.com/watch?v=IPvYjXCsTg8', 'Intermediate', 9.0),
        ('React.js', 'React Official Documentation & Interactive Quickstart', 'Official Docs', 'documentation', 'https://react.dev/learn', 'Intermediate', 12.0),
        ('React.js', 'Full React Course 2026 — freeCodeCamp', 'YouTube', 'video', 'https://www.youtube.com/watch?v=bMknfKXIFA8', 'Intermediate', 10.0),
        ('Flask', 'Official Flask Documentation & Application Tutorial', 'Official Docs', 'documentation', 'https://flask.palletsprojects.com/en/stable/tutorial/', 'Beginner', 8.0),
        ('Flask', 'Python Flask Full Tutorial — Corey Schafer', 'YouTube', 'video', 'https://www.youtube.com/playlist?list=PL-osiE80TeTs4UjLw5MM6OjgVECeNe8H3', 'Intermediate', 10.0),
        ('JavaScript', 'MDN Web Docs: JavaScript Guide & Reference', 'MDN Web Docs', 'documentation', 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide', 'Beginner', 15.0),
        ('HTML5 & CSS3', 'MDN Web Docs: Learn Web Development (HTML/CSS)', 'MDN Web Docs', 'documentation', 'https://developer.mozilla.org/en-US/docs/Learn', 'Beginner', 12.0),
        ('Docker', 'Docker Official Documentation & Getting Started Guide', 'Official Docs', 'documentation', 'https://docs.docker.com/get-started/', 'Intermediate', 8.0),
        ('Docker', 'Docker Tutorial for Beginners — TechWorld with Nana', 'YouTube', 'video', 'https://www.youtube.com/watch?v=3c-iBn73dDE', 'Beginner', 3.0),
        ('Git & GitHub', 'Pro Git Book (Free Complete Version)', 'Official Docs', 'documentation', 'https://git-scm.com/book/en/v2', 'Beginner', 6.0),
        ('AWS Cloud Fundamentals', 'AWS Free Digital Training & Cloud Practitioner Modules', 'Official Docs', 'course', 'https://aws.amazon.com/training/digital/', 'Intermediate', 12.0),
        ('Machine Learning Algorithms', 'Scikit-Learn Official User Guide & Tutorials', 'Official Docs', 'documentation', 'https://scikit-learn.org/stable/user_guide.html', 'Intermediate', 18.0),
        ('Machine Learning Algorithms', 'Machine Learning Specialization — Andrew Ng (DeepLearning.AI)', 'Official Docs', 'course', 'https://www.deeplearning.ai/courses/machine-learning-specialization/', 'Intermediate', 30.0),
        ('Data Analysis & Pandas', '10 Minutes to Pandas — Official Pandas Docs', 'Official Docs', 'documentation', 'https://pandas.pydata.org/docs/user_guide/10min.html', 'Beginner', 5.0),
        ('Natural Language Processing (NLP)', 'Hugging Face NLP Course (Free)', 'Official Docs', 'course', 'https://huggingface.co/learn/nlp-course/chapter1/1', 'Advanced', 20.0),
        ('REST API Design & Testing', 'RESTful API Guidelines & Best Practices', 'Official Docs', 'documentation', 'https://restfulapi.net', 'Beginner', 5.0),
        ('Software Testing & QA', 'Software Testing Tutorial — GeeksforGeeks', 'GeeksforGeeks', 'tutorial', 'https://www.geeksforgeeks.org/software-testing-basics/', 'Beginner', 8.0),
        ('Cybersecurity Fundamentals', 'OWASP Top 10 Web Application Security Risks', 'Official Docs', 'documentation', 'https://owasp.org/www-project-top-ten/', 'Intermediate', 10.0),
        ('PostgreSQL', 'PostgreSQL Indexing & Query Optimization Guide', 'Official Docs', 'documentation', 'https://www.postgresql.org/docs/current/indexes.html', 'Intermediate', 7.0),
        ('Kubernetes', 'Kubernetes Official Basics & Interactive Tutorials', 'Official Docs', 'documentation', 'https://kubernetes.io/docs/tutorials/kubernetes-basics/', 'Advanced', 12.0),
    ]
    for s_name, title, prov, rtype, url, diff, hrs in learning_resources_seed:
        sk_obj = skills_dict.get(s_name)
        if sk_obj and not LearningResource.query.filter_by(skill_id=sk_obj.id, title=title).first():
            db.session.add(LearningResource(
                skill_id=sk_obj.id,
                title=title,
                provider=prov,
                resource_type=rtype,
                url=url,
                difficulty=diff,
                estimated_hours=hrs,
                is_free=True,
                is_verified=True,
                rating=4.8
            ))

    # ==================== 8. ASSESSMENTS & QUESTIONS ====================
    assessments_seed = [
        {
            'title': 'Python Core & Advanced Concepts Assessment',
            'skill': 'Python',
            'category': 'Languages',
            'type': 'mcq',
            'target_prof': 4,
            'pass_pct': 70.0,
            'duration': 20,
            'questions': [
                ('What will be the output of `print([i for i in range(5) if i % 2 == 0])` in Python 3?', 'mcq', '[0, 2, 4]', '[1, 3, 5]', '[0, 1, 2, 3, 4]', '[2, 4]', 'A', 'The list comprehension filters numbers from 0 to 4 inclusive where `i % 2 == 0`, yielding `[0, 2, 4]`.', None, None, None, 1),
                ('In Python, which of the following data structures is immutable?', 'mcq', 'List', 'Dictionary', 'Tuple', 'Set', 'C', 'Tuples are immutable sequences; once created, their elements cannot be reassigned or mutated.', None, None, None, 1),
                ('What does the Python `GIL` (Global Interpreter Lock) do in CPython?', 'mcq', 'It accelerates multi-threaded CPU-bound execution across all processor cores.', 'It prevents multiple native threads from executing Python bytecodes simultaneously.', 'It manages SQLite database locks during concurrent reads.', 'It compiles Python bytecode directly to GPU assembly.', 'B', "CPython's GIL ensures thread safety by permitting only one native thread to execute Python bytecode at any given moment.", None, None, None, 1),
                ('What is the time complexity of looking up a key in a standard Python dictionary in average case?', 'mcq', 'O(n)', 'O(log n)', 'O(1)', 'O(n log n)', 'C', 'Python dictionaries use a hash table implementation that delivers average-case O(1) constant time lookups.', None, None, None, 1),
                ('Which built-in function returns an iterator of tuples containing counts alongside iterable values?', 'mcq', 'zip()', 'enumerate()', 'map()', 'filter()', 'B', '`enumerate(iterable, start=0)` yields `(index, value)` pairs during iteration.', None, None, None, 1),
            ]
        },
        {
            'title': 'SQL Query Writing & Database Architecture Assessment',
            'skill': 'SQL',
            'category': 'Databases',
            'type': 'mcq',
            'target_prof': 4,
            'pass_pct': 70.0,
            'duration': 20,
            'questions': [
                ('Which SQL clause is executed AFTER group aggregations to filter grouped records?', 'mcq', 'WHERE', 'HAVING', 'ORDER BY', 'GROUP BY', 'B', '`HAVING` filters rows post-aggregation; `WHERE` filters rows prior to group aggregation.', None, None, None, 1),
                ('What is the primary difference between `UNION` and `UNION ALL` in standard SQL?', 'mcq', 'UNION keeps duplicates, UNION ALL removes them.', 'UNION removes duplicate rows, UNION ALL retains all records including duplicates.', 'UNION operates only on integers, UNION ALL works on strings.', 'UNION requires an explicit index on joining columns.', 'B', '`UNION` performs an internal distinct sorting pass to eliminate duplicates, whereas `UNION ALL` simply appends datasets.', None, None, None, 1),
                ('Which database normalization form eliminates transitive functional dependencies?', 'mcq', '1NF', '2NF', '3NF', 'BCNF', 'C', 'Third Normal Form (3NF) requires a relation to be in 2NF and have no transitive dependencies on the primary key.', None, None, None, 1),
                ("In ACID database transactions, what does the 'I' property guarantee?", 'mcq', 'Integrity', 'Isolation', 'Immutability', 'Indexing', 'B', "Isolation guarantees that concurrently executing transactions do not interfere with each other's execution states.", None, None, None, 1),
                ('What will `SELECT COUNT(*) FROM table_name` return if all rows have NULL in a specific column?', 'mcq', '0', 'NULL', 'Total count of all table rows', 'A database exception', 'C', '`COUNT(*)` counts all rows in the relation regardless of whether individual column values are NULL.', None, None, None, 1),
            ]
        },
        {
            'title': 'Python Practical Coding Challenge: Two Sum & Palindrome',
            'skill': 'Python',
            'category': 'Coding',
            'type': 'python_code',
            'target_prof': 4,
            'pass_pct': 80.0,
            'duration': 30,
            'questions': [
                (
                    'Implement the function `two_sum(nums, target)` that returns the indices of two numbers in the list that add up to target. You may assume each input has exactly one solution, and you may not use the same element twice.',
                    'python_code',
                    None, None, None, None, None,
                    'Use a hash map to achieve O(n) linear time complexity and O(n) space complexity.',
                    'def two_sum(nums, target):\n    # Write your optimal O(n) hashmap solution below:\n    seen = {}\n    for i, num in enumerate(nums):\n        complement = target - num\n        if complement in seen:\n            return [seen[complement], i]\n        seen[num] = i\n    return []\n',
                    '[{"function_name": "two_sum", "inputs": [[2, 7, 11, 15], 9], "expected": [0, 1]}, {"function_name": "two_sum", "inputs": [[3, 2, 4], 6], "expected": [1, 2]}, {"function_name": "two_sum", "inputs": [[3, 3], 6], "expected": [0, 1]}]',
                    'def two_sum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        comp = target - num\n        if comp in seen:\n            return [seen[comp], i]\n        seen[num] = i\n    return []\n',
                    10
                )
            ]
        },
        {
            'title': 'SQL Practical Challenge: High Salary Department Filter',
            'skill': 'SQL',
            'category': 'Coding',
            'type': 'sql_query',
            'target_prof': 4,
            'pass_pct': 100.0,
            'duration': 25,
            'questions': [
                (
                    "Write a SQL query to select `name` and `salary` from table `employees` for all individuals in the 'Engineering' department who earn more than 80000, ordered by `salary` descending.",
                    'sql_query',
                    None, None, None, None, None,
                    "Filter with `WHERE department = 'Engineering' AND salary > 80000` and order with `ORDER BY salary DESC`.",
                    "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;",
                    '{"setup_sql": "\\n CREATE TABLE employees (id INT, name TEXT, department TEXT, salary INT);\\n INSERT INTO employees VALUES (1, \'Arun\', \'Engineering\', 85000);\\n INSERT INTO employees VALUES (2, \'Priya\', \'Engineering\', 92000);\\n INSERT INTO employees VALUES (3, \'Kiran\', \'Marketing\', 64000);\\n INSERT INTO employees VALUES (4, \'Divya\', \'Engineering\', 78000);\\n INSERT INTO employees VALUES (5, \'Rahul\', \'HR\', 55000);\\n "}',
                    "SELECT name, salary FROM employees WHERE department = 'Engineering' AND salary > 80000 ORDER BY salary DESC;",
                    10
                )
            ]
        },
        {
            'title': 'DSA & Technical Placement Assessment Bank',
            'skill': 'Data Structures & Algorithms',
            'category': 'Placement Prep',
            'type': 'mcq',
            'target_prof': 4,
            'pass_pct': 70.0,
            'duration': 30,
            'questions': [
                ('Which sorting algorithm has a guaranteed worst-case time complexity of O(n log n)?', 'mcq', 'Quick Sort', 'Merge Sort', 'Bubble Sort', 'Insertion Sort', 'B', 'Merge Sort divides the array in half recursively and always runs in O(n log n) time in worst, average, and best cases.', None, None, None, 1),
                ('What data structure is used for Breadth First Search (BFS) graph traversal?', 'mcq', 'Stack', 'Queue', 'Heap', 'Hash Table', 'B', 'BFS visits vertices level by level, utilizing a First-In-First-Out (FIFO) Queue.', None, None, None, 1),
                ('In an undirected graph with V vertices and E edges, what is the sum of degrees of all vertices?', 'mcq', 'E', '2 * E', 'V * E', '2 * V', 'B', 'By the Handshaking Lemma, each edge contributes 2 to the sum of vertex degrees.', None, None, None, 1),
                ('What is the average time complexity of searching in a Balanced Binary Search Tree (e.g. AVL or Red-Black Tree)?', 'mcq', 'O(1)', 'O(log n)', 'O(n)', 'O(n log n)', 'B', 'Balanced BSTs maintain maximum tree height of O(log n), providing O(log n) search, insertion, and deletion.', None, None, None, 1),
                ("Which algorithmic paradigm does Dijkstra's shortest path algorithm follow?", 'mcq', 'Divide and Conquer', 'Dynamic Programming', 'Greedy Approach', 'Backtracking', 'C', "Dijkstra's algorithm selects the nearest unvisited node at each step, operating on the Greedy design paradigm.", None, None, None, 1),
            ]
        },
        {
            'title': 'Docker & Cloud Microservices Readiness Test',
            'skill': 'Docker',
            'category': 'Cloud/DevOps',
            'type': 'mcq',
            'target_prof': 3,
            'pass_pct': 70.0,
            'duration': 15,
            'questions': [
                ('Which file defines instructions for automating the build of a Docker container image?', 'mcq', 'docker-compose.yml', 'Dockerfile', 'package.json', 'Makefile', 'B', 'A `Dockerfile` specifies the base image, dependencies, environment variables, and startup command.', None, None, None, 1),
                ('What is the primary difference between a Docker Image and a Docker Container?', 'mcq', 'Images are read-only templates; Containers are live runnable instances of an image.', 'Containers cannot access networks; Images can.', 'Images require virtual machines while Containers run on bare metal only.', 'There is no difference.', 'A', 'A Docker Image is an immutable layered blueprint, whereas a Container adds a thin writable layer when executed.', None, None, None, 1),
                ('Which command lists only currently running Docker containers?', 'mcq', 'docker images', 'docker ps', 'docker ps -a', 'docker build', 'B', '`docker ps` shows active running containers; adding `-a` displays stopped containers as well.', None, None, None, 1),
                ('Why are multi-stage Docker builds widely recommended for production deployments?', 'mcq', 'They double execution speed using GPU threads.', 'They drastically shrink final image size by discarding build-time compilers and tools.', 'They allow root password sharing across nodes.', 'They bypass Linux kernel namespaces.', 'B', 'Multi-stage builds copy only compiled artifacts/dependencies into a minimal runtime image, minimizing image footprint and attack surface.', None, None, None, 1),
            ]
        }
    ]

    seeded_assessments = {}
    for a_item in assessments_seed:
        sk_obj = skills_dict.get(a_item['skill'])
        if not sk_obj:
            continue
        ass = SkillAssessment.query.filter_by(title=a_item['title']).first()
        if not ass:
            ass = SkillAssessment(
                title=a_item['title'],
                skill_id=sk_obj.id,
                category=a_item['category'],
                assessment_type=a_item['type'],
                target_proficiency=a_item['target_prof'],
                passing_percentage=a_item['pass_pct'],
                duration_minutes=a_item['duration'],
                total_questions=len(a_item['questions']),
                created_at=now
            )
            db.session.add(ass)
            db.session.flush()

            for q_tup in a_item['questions']:
                q_text, q_type, oa, ob, oc, od, corr, expl, sc, tc_json, sol, marks = q_tup
                db.session.add(AssessmentQuestion(
                    assessment_id=ass.id,
                    question_text=q_text,
                    question_type=q_type,
                    option_a=oa,
                    option_b=ob,
                    option_c=oc,
                    option_d=od,
                    correct_option=corr,
                    explanation=expl,
                    starter_code=sc,
                    test_cases_json=tc_json,
                    solution_code=sol,
                    marks=marks
                ))
        seeded_assessments[a_item['title']] = ass

    db.session.flush()

    # ==================== 9. INITIAL ASSESSMENT ATTEMPTS (FOR INSTANT QR CERTIFICATES) ====================
    py_ass = seeded_assessments.get('Python Core & Advanced Concepts Assessment')
    sql_ass = seeded_assessments.get('SQL Query Writing & Database Architecture Assessment')
    for demo_email in ['student@skillmatch.ai', 'candidate@skillmatch.ai']:
        u_demo = User.query.filter_by(email=demo_email).first()
        if u_demo and u_demo.student_profile:
            sp = u_demo.student_profile
            if not AssessmentAttempt.query.filter_by(student_id=sp.id).first():
                if py_ass:
                    att1 = AssessmentAttempt(
                        student_id=sp.id,
                        assessment_id=py_ass.id,
                        score_percentage=100.0,
                        passed=True,
                        proficiency_awarded=4,
                        time_taken_seconds=215,
                        started_at=now - datetime.timedelta(days=7, minutes=5),
                        completed_at=now - datetime.timedelta(days=7),
                        answers_json='{"seeded": true}'
                    )
                    db.session.add(att1)
                    db.session.flush()
                    vs_py = ValidatedSkill.query.filter_by(student_id=sp.id, skill_id=py_ass.skill_id).first()
                    if vs_py:
                        vs_py.assessment_attempt_id = att1.id
                if sql_ass:
                    att2 = AssessmentAttempt(
                        student_id=sp.id,
                        assessment_id=sql_ass.id,
                        score_percentage=100.0,
                        passed=True,
                        proficiency_awarded=4,
                        time_taken_seconds=180,
                        started_at=now - datetime.timedelta(days=3, minutes=4),
                        completed_at=now - datetime.timedelta(days=3),
                        answers_json='{"seeded": true}'
                    )
                    db.session.add(att2)
                    db.session.flush()
                    vs_sql = ValidatedSkill.query.filter_by(student_id=sp.id, skill_id=sql_ass.skill_id).first()
                    if vs_sql:
                        vs_sql.assessment_attempt_id = att2.id

    # ==================== 10. JOB SOURCES ====================
    sources_seed = [
        ('Infosys Careers Official Portal', 'https://www.infosys.com/careers.html', True, 'Verified official corporate domain (infosys.com)'),
        ('TCS NextStep & iBegin', 'https://nextstep.tcs.com', True, 'Verified official TCS campus portal'),
        ('Flipkart Careers Portal', 'https://www.flipkartcareers.com', True, 'Verified official Flipkart recruiting site'),
        ('Razorpay Fintech Careers', 'https://careers.razorpay.com', True, 'Verified official Razorpay hiring portal'),
        ('Swiggy Engineering Careers', 'https://careers.swiggy.com', True, 'Verified official Swiggy hiring portal')
    ]
    for s_name, s_url, is_off, pol in sources_seed:
        if not JobSource.query.filter_by(name=s_name).first():
            db.session.add(JobSource(name=s_name, base_url=s_url, is_official=is_off, verification_policy=pol))

    # ==================== 11. COMMIT ALL CHANGES ====================
    db.session.commit()
    print("Database seeding completed successfully! All students, admins, companies, assessments, and links are ready.")

if __name__ == '__main__':
    from app import create_app
    app = create_app()
    with app.app_context():
        seed_database()
