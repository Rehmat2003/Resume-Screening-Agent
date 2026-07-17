import os
import re
from collections import Counter
import fitz  # PyMuPDF
import pdfplumber
import docx

# Predefined skill database for matching candidate and JD profiles
SKILL_DATABASE = [
    # Languages
    'Python', 'SQL', 'Go', 'Scala', 'Java', 'R', 'C++', 'C#', 'C', 'HTML', 'CSS', 'JavaScript', 'TypeScript', 'Rust', 'PHP',
    # ML/AI & Libraries
    'PyTorch', 'TensorFlow', 'scikit-learn', 'pandas', 'numpy', 'scipy', 'Keras', 'XGBoost', 'LightGBM',
    # GenAI & LLM
    'OpenAI', 'Groq', 'LangChain', 'LlamaIndex', 'RAG', 'sentence-transformers', 'NLP', 'deep learning', 'machine learning', 
    'computer vision', 'vector database', 'semantic search', 'fine-tuning', 'prompt engineering', 'embeddings',
    # Frameworks
    'FastAPI', 'Django', 'Flask', 'Spring Boot', 'React', 'Vue.js', 'Angular', 'TailwindCSS', 'Bootstrap', 'Celery', 'Redis',
    # Data & Ops
    'PostgreSQL', 'SQLite', 'MySQL', 'MongoDB', 'Redis', 'Snowflake', 'Redshift', 'Spark', 'Apache Spark', 'Kafka', 
    'Apache Kafka', 'Airflow', 'Apache Airflow', 'ChromaDB', 'Pinecone', 'pgvector', 'Weaviate', 'Milvus',
    # Cloud & DevOps
    'Docker', 'Git', 'AWS', 'Kubernetes', 'CI/CD', 'Terraform', 'Linux', 'GCP', 'Google Cloud', 'Azure', 'Jenkins',
    # Management & Methodologies
    'Project Management', 'Agile', 'Scrum', 'Kanban', 'Jira', 'Confluence', 'PMP', 'CSPO', 'Product Management'
]

def read_pdf(file_path: str) -> str:
    """Extract text from a PDF using PyMuPDF (fitz) with pdfplumber as fallback."""
    text = ""
    try:
        # Try PyMuPDF
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
    except Exception as e:
        # Fallback to pdfplumber
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += (page.extract_text() or "") + "\n"
        except Exception as ex:
            print(f"Error reading PDF {file_path}: {ex} (Primary error: {e})")
    return text

def read_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    text = ""
    try:
        doc = docx.Document(file_path)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        # Extract text from tables if any
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    text += " | ".join(row_text) + "\n"
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {e}")
    return text

def read_txt(file_path: str) -> str:
    """Extract text from a plain TXT file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading TXT {file_path}: {e}")
        return ""

def parse_file(file_path: str) -> str:
    """Determine the file extension and parse the text content."""
    ext = os.path.splitext(file_path.lower())[1]
    if ext == '.pdf':
        return read_pdf(file_path)
    elif ext in ['.docx', '.doc']:
        return read_docx(file_path)
    elif ext == '.txt':
        return read_txt(file_path)
    else:
        return ""

def extract_name(text: str, file_path: str = "") -> str:
    """Extract candidate name from the first few lines, or fall back to the file name."""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Analyze the first 5 non-empty lines
    for line in lines[:5]:
        # Filter out contact info lines
        if '@' in line or 'http' in line or 'www' in line:
            continue
        if any(c in line for c in ['|', ':', '/', '\\']):
            continue
        # Filter out lines containing common resume templates
        if any(w in line.lower() for w in ['resume', 'curriculum', 'cv', 'page', 'summary', 'contact', 'profile', 'skills', 'experience', 'education']):
            continue
        # Standard name match: 2-3 capitalized words
        words = line.split()
        if 1 <= len(words) <= 4 and re.match(r'^[a-zA-Z\s\.\'\-]+$', line):
            return line
            
    # Fallback to parsing file name
    if file_path:
        base = os.path.basename(file_path)
        name_part = os.path.splitext(base)[0]
        # Remove common prefixes like 'candidate_1_' or 'resume_'
        name_part = re.sub(r'^(candidate_\d+_|resume_)', '', name_part)
        name_part = name_part.replace('_', ' ').replace('-', ' ')
        return name_part.title()
        
    return "Unknown Candidate"

def extract_email(text: str) -> str:
    """Extract email address using regex."""
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    return match.group(0) if match else "N/A"

def extract_phone(text: str) -> str:
    """Extract phone number using standard international and national patterns."""
    pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    match = re.search(pattern, text)
    return match.group(0) if match else "N/A"

def extract_skills(text: str) -> list:
    """Scan candidate text against a predefined database of skills."""
    text_lower = text.lower()
    matched_skills = []
    
    for skill in SKILL_DATABASE:
        skill_esc = re.escape(skill.lower())
        # Use boundary matching for shorter acronyms/languages
        if len(skill) <= 3 or skill.lower() in ['go', 'r', 'git', 'aws', 'sql', 'nlp', 'rag']:
            pattern = rf'\b{skill_esc}\b'
        else:
            pattern = rf'{skill_esc}'
            
        # Special C++ check
        if skill.lower() == 'c++':
            pattern = r'c\+\+'
            
        if re.search(pattern, text_lower):
            matched_skills.append(skill)
            
    return sorted(list(set(matched_skills)))

def extract_experience_years(text: str) -> float:
    """Estimate candidate's years of experience based on text keywords and date spans."""
    text_lower = text.lower()
    
    # 1. Search for explicit experience declarations (e.g. "5+ years of experience")
    patterns = [
        r'(\d+(?:\.\d+)?)\+?\s*years?(?:\s+of)?\s+experience',
        r'experience\s*(?:of)?\s*(\d+(?:\.\d+)?)\+?\s*years',
        r'(\d+(?:\.\d+)?)\+?\s*yrs?(?:\s+of)?\s+experience'
    ]
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            try:
                years = max(float(m) for m in matches)
                if 0.5 <= years <= 40:
                    return years
            except ValueError:
                pass
                
    # 2. Heuristical range calculator: find date intervals (e.g. 2018 - 2022)
    range_pattern = r'\b(19\d{2}|20\d{2})\s*(?:-|–|to)\s*(19\d{2}|20\d{2}|present|current|now)\b'
    ranges = re.findall(range_pattern, text_lower)
    
    current_year = 2026  # Setting anchor year relative to system time
    total_years = 0.0
    
    for start_str, end_str in ranges:
        try:
            start_yr = int(start_str)
            if end_str in ['present', 'current', 'now']:
                end_yr = current_year
            else:
                end_yr = int(end_str)
            
            diff = end_yr - start_yr
            if 0 < diff <= 15:  # Sanity check for single employment lengths
                total_years += diff
        except ValueError:
            pass
            
    if total_years > 0:
        return min(total_years, 40.0)
        
    return 2.0  # Safe default fallback

def extract_education(text: str) -> dict:
    """Extract education level and classify it numerically (PhD=5, Masters=4, Bachelors=3, Associate=2, HS=1, None=0)."""
    text_lower = text.lower()
    
    if any(term in text_lower for term in ['phd', 'ph.d.', 'doctor of philosophy', 'doctorate']):
        return {'level': 5, 'degree': 'PhD', 'text': 'PhD / Doctorate'}
    elif any(term in text_lower for term in ['master', 'm.s.', 'm.tech', 'mba', 'm.b.a.', 'm.sc.']):
        return {'level': 4, 'degree': 'Master', 'text': 'Master\'s Degree'}
    elif any(term in text_lower for term in ['bachelor', 'b.s.', 'b.tech', 'b.a.', 'bfa', 'b.f.a.', 'b.sc.']):
        return {'level': 3, 'degree': 'Bachelor', 'text': 'Bachelor\'s Degree'}
    elif any(term in text_lower for term in ['associate degree', 'associate\'s']):
        return {'level': 2, 'degree': 'Associate', 'text': 'Associate\'s Degree'}
    elif any(term in text_lower for term in ['high school', 'diploma']):
        return {'level': 1, 'degree': 'High School', 'text': 'High School'}
        
    return {'level': 0, 'degree': 'None', 'text': 'Not Specified'}

def extract_certifications(text: str) -> list:
    """Scan candidate resume text for common technical and professional certifications."""
    certs_db = [
        'AWS', 'Amazon Web Services', 'Azure', 'Google Cloud', 'GCP', 'PMP', 'Scrum', 'Certified Scrum', 
        'CISSP', 'Docker', 'Kubernetes', 'CompTIA', 'TensorFlow Developer', 'NVIDIA', 'Java Certified', 
        'ITIL', 'CCNA', 'Six Sigma'
    ]
    matched_certs = []
    text_lower = text.lower()
    for cert in certs_db:
        if cert.lower() in text_lower:
            if len(cert) <= 3:
                pattern = rf'\b{re.escape(cert.lower())}\b'
            else:
                pattern = re.escape(cert.lower())
            if re.search(pattern, text_lower):
                matched_certs.append(cert)
    return matched_certs

def extract_projects(text: str) -> list:
    """Attempt to extract bullet list or line descriptions of projects."""
    projects = []
    lines = text.split('\n')
    in_projects = False
    
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            continue
        if any(p == line_strip.upper().replace(':', '') for p in ['PROJECTS', 'KEY PROJECTS', 'SELECTED PROJECTS', 'PERSONAL PROJECTS']):
            in_projects = True
            continue
        if in_projects and line_strip.isupper() and len(line_strip) < 20 and not any(kw in line_strip.lower() for kw in ['project', 'key']):
            in_projects = False
            
        if in_projects:
            if line_strip.startswith(('-', '*', '•')) or (len(line_strip) > 20 and ':' in line_strip[:25]):
                projects.append(line_strip.lstrip('-*• ').strip())
                
    # Fallback heuristic if no project section headers found
    if not projects:
        for line in lines:
            line_strip = line.strip()
            if ':' in line_strip[:25] and any(kw in line_strip.lower() for kw in ['system', 'app', 'engine', 'platform', 'tool', 'manager', 'website']):
                projects.append(line_strip)
                
    return projects[:5]

def parse_resume(file_path: str) -> dict:
    """Parse entire resume and compile structural candidate dict."""
    text = parse_file(file_path)
    if not text.strip():
        # Handle empty/unreadable file
        return {
            'file_name': os.path.basename(file_path),
            'name': extract_name("", file_path),
            'email': 'N/A',
            'phone': 'N/A',
            'skills': [],
            'experience_years': 0.0,
            'education': {'level': 0, 'degree': 'None', 'text': 'Not Specified'},
            'certifications': [],
            'projects': [],
            'raw_text': ""
        }
        
    edu_info = extract_education(text)
    
    return {
        'file_name': os.path.basename(file_path),
        'name': extract_name(text, file_path),
        'email': extract_email(text),
        'phone': extract_phone(text),
        'skills': extract_skills(text),
        'experience_years': extract_experience_years(text),
        'education': edu_info,
        'certifications': extract_certifications(text),
        'projects': extract_projects(text),
        'raw_text': text
    }

def parse_jd(file_path: str) -> dict:
    """Parse job description file and extract key parameters."""
    text = parse_file(file_path)
    if not text.strip():
        return {
            'skills': [],
            'education_level': 0,
            'education_text': 'Not Specified',
            'experience_years': 0.0,
            'keywords': [],
            'raw_text': ""
        }
        
    extracted_skills = extract_skills(text)
    edu_info = extract_education(text)
    exp_years = extract_experience_years(text)
    
    # Keyword extraction
    words = re.findall(r'\b\w{4,}\b', text.lower())
    stop_words = {
        'about', 'role', 'team', 'work', 'with', 'your', 'will', 'that', 'from', 'this', 'have', 
        'must', 'plus', 'preferred', 'required', 'skills', 'experience', 'education', 'degree',
        'looking', 'candidate', 'responsibilities', 'duties'
    }
    keywords = [w for w in words if w not in stop_words]
    top_keywords = [item[0] for item in Counter(keywords).most_common(10)]
    
    return {
        'skills': extracted_skills,
        'education_level': edu_info['level'],
        'education_text': edu_info['text'],
        'experience_years': exp_years,
        'keywords': top_keywords,
        'raw_text': text
    }
