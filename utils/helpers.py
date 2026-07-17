import os
import shutil
import docx
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

def ensure_directories():
    """Ensure that all required project directories exist."""
    base_dirs = ['resumes', 'jd', 'output', 'sample_data', 'screenshots']
    for d in base_dirs:
        os.makedirs(d, exist_ok=True)

def _create_pdf(file_path, data):
    """Programmatically generate a beautifully styled PDF resume."""
    doc = SimpleDocTemplate(
        file_path, 
        pagesize=letter, 
        rightMargin=50, 
        leftMargin=50, 
        topMargin=50, 
        bottomMargin=50
    )
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor='#1E3A8A', # Dark Blue
        alignment=TA_CENTER,
        spaceAfter=8
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor='#4B5563', # Gray
        alignment=TA_CENTER,
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'DocSection',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor='#0D9488', # Teal
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13.5,
        textColor='#1F2937', # Dark Gray
        spaceAfter=6
    )

    story = []
    
    # Candidate Header
    story.append(Paragraph(data['name'], title_style))
    contact_info = f"Email: {data['email']} | Phone: {data['phone']}"
    if 'address' in data:
        contact_info += f" | Address: {data['address']}"
    story.append(Paragraph(contact_info, subtitle_style))
    story.append(Spacer(1, 5))
    
    # Render sections
    sections = [
        ('SUMMARY', data.get('summary', '')),
        ('EXPERIENCE', data.get('experience', '')),
        ('EDUCATION', data.get('education', '')),
        ('SKILLS', data.get('skills_text', '')),
        ('PROJECTS', data.get('projects', '')),
        ('CERTIFICATIONS', data.get('certifications', ''))
    ]
    
    for title, text in sections:
        if text:
            story.append(Paragraph(title, section_style))
            for line in text.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, body_style))
            story.append(Spacer(1, 5))
            
    doc.build(story)

def _create_docx(file_path, data):
    """Programmatically generate a styled DOCX resume."""
    doc = docx.Document()
    
    # Main Header
    title = doc.add_heading(data['name'], level=0)
    title.alignment = 1 # Center
    
    contact_info = f"Email: {data['email']} | Phone: {data['phone']}"
    if 'address' in data:
        contact_info += f" | Address: {data['address']}"
    p = doc.add_paragraph(contact_info)
    p.alignment = 1 # Center
    
    sections = [
        ('SUMMARY', data.get('summary', '')),
        ('EXPERIENCE', data.get('experience', '')),
        ('EDUCATION', data.get('education', '')),
        ('SKILLS', data.get('skills_text', '')),
        ('PROJECTS', data.get('projects', '')),
        ('CERTIFICATIONS', data.get('certifications', ''))
    ]
    
    for title_text, text in sections:
        if text:
            doc.add_heading(title_text, level=1)
            for line in text.split('\n'):
                if line.strip():
                    doc.add_paragraph(line)
                    
    doc.save(file_path)

def _create_txt(file_path, data):
    """Programmatically generate a plain text resume."""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(f"{data['name']}\n")
        f.write(f"Email: {data['email']} | Phone: {data['phone']}\n")
        if 'address' in data:
            f.write(f"Address: {data['address']}\n")
        f.write("\n")
        
        sections = [
            ('SUMMARY', data.get('summary', '')),
            ('EXPERIENCE', data.get('experience', '')),
            ('EDUCATION', data.get('education', '')),
            ('SKILLS', data.get('skills_text', '')),
            ('PROJECTS', data.get('projects', '')),
            ('CERTIFICATIONS', data.get('certifications', ''))
        ]
        
        for title_text, text in sections:
            if text:
                f.write(f"=== {title_text} ===\n")
                f.write(f"{text}\n\n")

def generate_sample_data(force=False):
    """Generate sample resumes and job description if they don't exist yet."""
    ensure_directories()
    
    # 1. Sample Job Description
    jd_path = os.path.join('jd', 'sample_jd.txt')
    if force or not os.path.exists(jd_path):
        jd_text = """JOB TITLE: Senior AI & Python Backend Engineer
LOCATION: Remote, USA
EXPERIENCE REQUIRED: 5+ Years
EDUCATION REQUIRED: Bachelor's Degree in Computer Science, Software Engineering, or equivalent fields. Master's or PhD preferred.

ABOUT THE ROLE:
We are looking for a Senior AI & Python Backend Engineer to join our growing AI Agent platform team. You will build highly scalable APIs, design agentic workflows, integrate state-of-the-art LLMs, and optimize information extraction systems.

REQUIRED SKILLS:
- Core Languages: Python, SQL
- Libraries & Frameworks: FastAPI, Django, PyTorch, scikit-learn, pandas, numpy
- AI & LLMs: OpenAI API, Groq, LangChain, LlamaIndex, RAG (Retrieval-Augmented Generation)
- Data Stores: PostgreSQL, Vector Databases (Chroma, Pinecone, pgvector)
- Tools & Devops: Docker, Git, AWS, CI/CD pipelines
- Strong communication, system design, and software engineering practices.

PREFERRED SKILLS:
- Experience with Kubernetes and container orchestration.
- Publications in NLP or deep learning.
- Knowledge of sentence-transformers and semantic search models.

DUTIES & RESPONSIBILITIES:
- Design and deploy production-grade LLM applications and agentic systems.
- Build and optimize API services with Python/FastAPI.
- Implement vector search, custom embedding pipelines, and semantic search.
- Collaborate with product managers and frontend teams to deliver clean AI features.
"""
        with open(jd_path, 'w', encoding='utf-8') as f:
            f.write(jd_text)

    # Check if there are already resumes
    resume_files = os.listdir('resumes')
    if not force and len(resume_files) >= 10:
        return

    # 10 realistic candidate descriptions
    candidates = [
        # Candidate 1: AI Engineer (PhD, excellent fit)
        {
            'name': 'Dr. Sarah Jenkins',
            'email': 'sarah.jenkins@ai-research.io',
            'phone': '+1 (555) 019-2834',
            'address': 'San Francisco, CA',
            'summary': 'Senior AI Research Engineer with a PhD in Computer Science and 6 years of industry experience building generative AI applications. Expert in PyTorch, NLP, LangChain, RAG systems, and Vector Databases. Highly proficient in Python and database optimization.',
            'experience': 'Lead AI Engineer at AgenticLabs (2022 - Present)\n- Developed a custom RAG chatbot reducing customer support load by 45%.\n- Built vector indexing pipelines using pgvector and Pinecone.\n- Supervised 3 junior engineers and structured deployment pipelines using Docker and Kubernetes on AWS.\n\nMachine Learning Engineer at NeuralCore (2018 - 2022)\n- Designed and trained transformers models for text summarization.\n- Implemented FastAPI backend APIs handling over 10M daily requests.\n- Optimized PyTorch model training times by 35% using distributed computing.',
            'education': 'PhD in Computer Science (Specialization in NLP) - Stanford University (2018)\nBachelor of Science in Computer Science - UC Berkeley (2014)',
            'skills_text': 'Python, PyTorch, scikit-learn, pandas, numpy, SQL, FastAPI, Django, OpenAI, Groq, LangChain, RAG, ChromaDB, Pinecone, Docker, Git, AWS, Kubernetes',
            'projects': 'SearchCore: Semantic search engine utilizing sentence-transformers for real-time document retrieval.\nAgenticFlow: Custom workflow orchestrator for multi-agent LLM systems.',
            'certifications': 'AWS Certified Solutions Architect\nNVIDIA Deep Learning Institute Specialist',
            'format': 'pdf'
        },
        # Candidate 2: Python Developer (Bachelors, very good fit)
        {
            'name': 'Alex Rivera',
            'email': 'alex.rivera.dev@gmail.com',
            'phone': '+1 (555) 348-9012',
            'address': 'Austin, TX',
            'summary': 'Senior Python Backend Developer with 7 years of experience. Expert in designing high-performance REST and GraphQL APIs using FastAPI, Django, and Flask. Strong experience in cloud deployments (AWS, Docker) and vector databases.',
            'experience': 'Senior Backend Engineer at CloudTech Systems (2020 - Present)\n- Led migration from monolithic architecture to FastAPI microservices on AWS.\n- Integrated OpenAI API for automatic summary generation of financial records.\n- Designed PostgreSQL databases with complex triggers and optimized search queries.\n\nPython Developer at WebSolutions Inc (2017 - 2020)\n- Created web platforms using Django, Celery, and Redis.\n- Automated infrastructure provisioning with Terraform and Docker.',
            'education': 'Bachelor of Science in Software Engineering - University of Texas at Austin (2017)',
            'skills_text': 'Python, FastAPI, Django, SQL, PostgreSQL, Docker, AWS, Git, OpenAI, LangChain, Redis, Celery, pandas, numpy, scikit-learn',
            'projects': 'FinSight: Financial transactions parser incorporating OpenAI API for classifying expenses.\nSecureGate: OAuth2 authentication server built using FastAPI.',
            'certifications': 'Docker Certified Associate',
            'format': 'pdf'
        },
        # Candidate 3: ML Engineer (Masters, very good fit)
        {
            'name': 'David Chen',
            'email': 'david.chen@ml-insights.com',
            'phone': '+1 (555) 456-7890',
            'address': 'Seattle, WA',
            'summary': 'Machine Learning Engineer with 4 years of experience. Specialist in deep learning, NLP, and model optimization. Proficient in PyTorch, scikit-learn, pandas, NumPy, and embedding models. Strong Python backend skills.',
            'experience': 'ML Engineer at SmartSearch Corp (2021 - Present)\n- Built semantic search capabilities using sentence-transformers (all-MiniLM-L6-v2).\n- Deployed production ML models using Docker, Kubernetes, and FastAPI.\n- Created automated validation pipelines for unstructured text data.\n\nData Analyst at AnalyticsHQ (2020 - 2021)\n- Developed Python scripts for ETL pipelines and data visualization.\n- Performed statistical regression analysis on sales data.',
            'education': 'Master of Science in Data Science - University of Washington (2020)\nBachelor of Science in Mathematics - Western Washington University (2018)',
            'skills_text': 'Python, PyTorch, scikit-learn, pandas, numpy, SQL, FastAPI, Docker, Kubernetes, Git, sentence-transformers, NLP, Pinecone, pgvector',
            'projects': 'RecruiterMind: Match candidate resumes against JDs using custom embedding similarity.\nNetGraph: Visualization tool for data clusters using Plotly.',
            'certifications': 'Google Professional Machine Learning Engineer',
            'format': 'docx'
        },
        # Candidate 4: Backend Developer (Bachelors, solid backend, less AI)
        {
            'name': 'Michael Vance',
            'email': 'mvance.dev@yahoo.com',
            'phone': '+1 (555) 890-1234',
            'address': 'Chicago, IL',
            'summary': 'Senior Backend Developer with 8 years of experience. Highly skilled in Go, Python, and SQL databases. Strong experience in scalable architectures, microservices, containerization, and cloud infrastructure.',
            'experience': 'Principal Developer at Enterprise Solutions (2019 - Present)\n- Architected Go microservices handling 50k requests per second.\n- Maintained legacy Python/Django projects and optimized SQL queries in PostgreSQL.\n- Spearheaded DevOps practices utilizing GitLab CI/CD, Kubernetes, and AWS.\n\nBackend Engineer at TradeFlow (2016 - 2019)\n- Programmed trade execution APIs using Python and C++.\n- Configured Redis caches and PostgreSQL database replication.',
            'education': 'Bachelor of Science in Computer Science - University of Illinois (2015)',
            'skills_text': 'Python, SQL, PostgreSQL, Docker, AWS, Git, Go, Kubernetes, Redis, Django, FastAPI, Linux, CI/CD',
            'projects': 'LogStream: High-throughput log ingestion server written in Go.\nDB-Optimize: Python-based CLI tool to detect performance bottlenecks in PostgreSQL databases.',
            'certifications': 'Kubernetes Administrator (CKA)\nAWS Certified Developer',
            'format': 'docx'
        },
        # Candidate 5: Data Scientist (Masters, good analytics, decent python)
        {
            'name': 'Elena Rostova',
            'email': 'elena.rostova@data-trends.net',
            'phone': '+1 (555) 789-0123',
            'address': 'Boston, MA',
            'summary': 'Data Scientist with 5 years of experience applying machine learning algorithms to solve business problems. Extensive experience with Python, R, SQL, scikit-learn, pandas, and numpy. Passionate about feature engineering and data visualization.',
            'experience': 'Lead Data Scientist at MarketPulse (2021 - Present)\n- Developed predictive modeling pipelines for customer churn forecasting.\n- Designed SQL queries and pandas scripts for extraction and data manipulation.\n- Built Streamlit dashboards to showcase predictive models to executives.\n\nData Scientist at BioMetrics (2019 - 2021)\n- Analyzed clinical trials data using R and Python.\n- Applied unsupervised clustering algorithms to patient genomic datasets.',
            'education': 'Master of Science in Statistics - Boston University (2019)\nBachelor of Science in Biology - Northeastern University (2017)',
            'skills_text': 'Python, scikit-learn, pandas, numpy, SQL, PostgreSQL, Git, R, Streamlit, Plotly, Tableau, Machine Learning, Statistics',
            'projects': 'PulsePredict: Streamlit app simulating customer metrics dynamically.\nClustBio: Unsupervised genomic clustering package for DNA datasets.',
            'certifications': 'Professional Scrum Master I',
            'format': 'pdf'
        },
        # Candidate 6: Senior Data Engineer (Masters, good backend/python, lacks LLM)
        {
            'name': 'Robert Martinez',
            'email': 'r.martinez@data-foundry.org',
            'phone': '+1 (555) 234-5678',
            'address': 'Denver, CO',
            'summary': 'Data Engineer with 9 years of experience. Expert in designing ETL pipelines, data warehouses, and streaming applications. Strong capabilities in Python, Scala, SQL, Spark, and Kafka. Enthusiastic about robust data systems.',
            'experience': 'Lead Data Engineer at DataFoundry (2018 - Present)\n- Developed real-time streaming data ingestion pipelines using Apache Kafka and Spark.\n- Created ETL framework in Python that cut ingestion cycles by 50%.\n- Designed database schemas on Snowflake and AWS Redshift.\n\nData Engineer at LogiCorp (2015 - 2018)\n- Maintained Hadoop clusters and optimized Spark jobs.\n- Built scheduling systems with Apache Airflow and wrote SQL queries for reporting.',
            'education': 'Master of Science in Information Systems - University of Colorado (2015)\nBachelor of Science in Computer Engineering - Colorado State University (2013)',
            'skills_text': 'Python, SQL, PostgreSQL, Docker, AWS, Git, Apache Spark, Apache Kafka, Apache Airflow, Snowflake, Redshift, Scala, Linux',
            'projects': 'StreamFlow: Automated Kafka topic replication script tool.\nS3-Loader: Multi-threaded Python utility upload utility.',
            'certifications': 'AWS Big Data Specialty\nSnowflake SnowPro Core',
            'format': 'pdf'
        },
        # Candidate 7: Junior Python Developer (Bachelors, low experience)
        {
            'name': 'Chloe Adams',
            'email': 'chloe.adams@student.edu',
            'phone': '+1 (555) 567-8901',
            'address': 'Atlanta, GA',
            'summary': 'Enthusiastic Junior Software Developer and recent graduate. 1 year of internship experience. Highly motivated to learn backend development. Experienced with Python, HTML/CSS, Git, and SQL basics.',
            'experience': 'Software Engineer Intern at AppBuilders (Summer 2023)\n- Wrote unit tests for Python backend applications using pytest.\n- Fixed bugs in web layout using HTML/CSS and JavaScript.\n- Participated in daily scrum stand-ups and code reviews.\n\nComputer Lab Assistant at Georgia Tech (2021 - 2023)\n- Supported students with debugging Python and Java programming assignments.',
            'education': 'Bachelor of Science in Computer Science - Georgia Institute of Technology (2023)',
            'skills_text': 'Python, SQL, Git, HTML, CSS, JavaScript, Flask, pytest, SQLite',
            'projects': 'TaskBuddy: Simple task manager built in Python using Flask.\nPortfolioWeb: Responsive developer portfolio built using HTML and vanilla CSS.',
            'certifications': 'Python Institute Certified Associate Python Programmer',
            'format': 'docx'
        },
        # Candidate 8: Frontend Developer (Bachelors, mismatch for backend/AI)
        {
            'name': 'Liam O\'Connor',
            'email': 'liam.oconnor@frontend-studios.com',
            'phone': '+1 (555) 678-9012',
            'address': 'New York, NY',
            'summary': 'Creative Frontend Developer with 5 years of experience building beautiful, responsive, and accessible web interfaces. Expert in React, TypeScript, and modern CSS frameworks. Experienced with UI/UX prototyping and Webpack.',
            'experience': 'Senior Frontend Developer at PixelPerfect (2021 - Present)\n- Re-architected front-end design system using React and styled-components.\n- Optimized web assets reducing page loading times by 40%.\n- Collaborated with UI/UX designers to translate Figma frames into responsive code.\n\nFrontend Engineer at WebCraft (2019 - 2021)\n- Programmed interactive dashboards using Vue.js and TypeScript.\n- Integrated RESTful APIs with Axios and handled client state using Vuex.',
            'education': 'Bachelor of Fine Arts in Web Design - Rochester Institute of Technology (2019)',
            'skills_text': 'HTML, CSS, JavaScript, TypeScript, React, Vue.js, Git, UI/UX, Figma, TailwindCSS, Webpack, Responsive Design',
            'projects': 'DashBoardX: Client analytics portal built in React and TailwindCSS.\nDrawFlow: Online digital canvas utilizing HTML5 and JavaScript.',
            'certifications': 'Certified Web Accessibility Specialist (IAAP)',
            'format': 'txt'
        },
        # Candidate 9: Project Manager (Masters, total mismatch)
        {
            'name': 'Patricia Sterling',
            'email': 'pster.pm@comcast.net',
            'phone': '+1 (555) 901-2345',
            'address': 'Miami, FL',
            'summary': 'Certified Project Manager (PMP) with 7 years of experience steering software delivery teams. Proven track record in Agile methodologies, scrum ceremonies, budget tracking, and stakeholder communication. Focused on delivering projects on time and in scope.',
            'experience': 'Technical Project Manager at DeliveryCore (2020 - Present)\n- Managed cross-functional software engineering teams of 12 members.\n- Reduced release cycle time by 20% by implementing Kanban metrics.\n- Communicated project roadmaps and milestones directly to C-level stakeholders.\n\nScrum Master at Solutions Group (2017 - 2020)\n- Facilitated sprint planning, retrospectives, and daily stand-ups.\n- Shielded team from scope creep and resolved operational impediments.',
            'education': 'Master of Business Administration (MBA) - University of Miami (2017)\nBachelor of Arts in Communications - Florida State University (2014)',
            'skills_text': 'Project Management, Agile, Scrum, Kanban, Jira, Confluence, PMP, Communication, Risk Management, Budgeting, Leadership',
            'projects': 'EnterpriseLaunch: Successfully delivered a SaaS platform migrations within an 8-month timeline.\nAgileJump: Conducted internal training for 40+ staff on transition to agile framework.',
            'certifications': 'Project Management Professional (PMP)\nCertified Scrum Product Owner (CSPO)',
            'format': 'pdf'
        },
        # Candidate 10: ML Engineer (Masters, excellent fit)
        {
            'name': 'Vikram Malhotra',
            'email': 'vikram.malhotra@ml-labs.org',
            'phone': '+1 (555) 876-5432',
            'address': 'San Jose, CA',
            'summary': 'Senior ML & AI Engineer with 6 years of experience. Expert in deep learning, NLP, transformer architectures, and RAG systems. Deployed multi-agent systems using LangChain and FastAPI in containerized environments.',
            'experience': 'AI Solutions Architect at Apex Intelligence (2021 - Present)\n- Architected an automated document summarization pipeline using LangChain, Groq, and Pinecone.\n- Developed and scaled Python microservices using FastAPI and Docker.\n- Maintained pgvector database clusters for vector-based semantic search.\n\nML Engineer at VisionAI (2018 - 2021)\n- Designed and trained deep learning models in PyTorch for classification tasks.\n- Cleaned and prepared large datasets using pandas, NumPy, and scikit-learn.\n- Deployed production ML models on AWS SageMaker.',
            'education': 'Master of Science in Computer Science - San Jose State University (2018)\nBachelor of Technology in Computer Science - IIT Bombay (2016)',
            'skills_text': 'Python, PyTorch, scikit-learn, pandas, numpy, SQL, PostgreSQL, FastAPI, Docker, AWS, Git, OpenAI, Groq, LangChain, RAG, ChromaDB, Pinecone, pgvector, Git',
            'projects': 'AgentChat: Orchestration library for connecting LLMs to PostgreSQL.\nNLP-Pipeline: Core preprocessing and embedding library using sentence-transformers.',
            'certifications': 'AWS Certified Machine Learning - Specialty',
            'format': 'pdf'
        }
    ]

    for i, c in enumerate(candidates, 1):
        filename = f"candidate_{i}_{c['name'].lower().replace(' ', '_').replace('.', '')}"
        ext = c['format']
        dest_path = os.path.join('resumes', f"{filename}.{ext}")
        if os.path.exists(dest_path):
            continue
            
        if ext == 'pdf':
            _create_pdf(dest_path, c)
        elif ext == 'docx':
            _create_docx(dest_path, c)
        elif ext == 'txt':
            _create_txt(dest_path, c)
            
    print(f"Generated sample JD and {len(candidates)} candidate resumes.")
