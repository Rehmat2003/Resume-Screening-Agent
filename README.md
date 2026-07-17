<<<<<<< HEAD
# ScreenAI: Candidate Screening & Ranking Agent

ScreenAI is a production-quality AI Resume Screening Agent built to parse resumes (PDF, DOCX, TXT), compare them against a Job Description, and rank candidate fit using Natural Language Processing (NLP) semantic embeddings and detailed multi-criteria weights. ScreenAI leverages the **Groq API** (using Llama-3.3-70b-versatile) to act as an automated HR recruiter, summarizing candidate profiles, articulating strengths and gaps, highlighting missing skills, and providing clear hiring recommendations.

---

## Architecture Diagram

```mermaid
graph TD
    A[Upload Resumes & JD] --> B[Resume & JD Parsers]
    B --> C[Feature Extraction]
    C --> D1[Sentence Transformer Embeddings]
    C --> D2[Skill List Intersection]
    C --> D3[Experience & Education Rules]
    D1 & D2 & D3 --> E[Scoring & Ranking Engine]
    E --> F[Groq LLM Recruiter Feedback]
    F & E --> G[Plotly Visualization Dashboard]
    G --> H[Export CSV/JSON & View Profiles]
```

---

## Key Features

1. **Multi-Format Parsing**: Extracts text from PDFs (via PyMuPDF & pdfplumber), DOCX (via python-docx), and plain TXT.
2. **Feature Extraction Heuristics**: Extracts candidate metadata such as Name, Email, Phone number, Skills, estimated years of experience, highest education tier, certifications, and project lists.
3. **Advanced Semantic Scoring**: Embeds documents using Sentence-Transformers (`all-MiniLM-L6-v2`) to perform semantic similarity matching instead of simple keyword searching.
4. **Weighted Ranking Engine**: Aggregates suitability using the industry-aligned formula:
   $$\text{Final Score} = 60\%\text{ Semantic Similarity} + 20\%\text{ Skill Match} + 10\%\text{ Experience Match} + 10\%\text{ Education Match}$$
5. **HR Recruiter AI**: Integrates with Groq API for Llama models to generate detailed profile summaries, candidate strengths and weaknesses, missing required skills, and clear hiring recommendations.
6. **Graceful Failbacks**: Fully operational rule-based fallback system that simulates candidate AI profiles if Groq API keys are missing or connections time out.
7. **Sleek Data Dashboard**: Interactive Streamlit GUI displaying a ranked candidate leaderboard, side-by-side Plotly analysis charts, and a detailed Candidate Profile Explorer.

---

## Folder Structure

```text
ResumeScreeningAgent/
├── app.py                     # Main Streamlit dashboard interface
├── requirements.txt           # Python package dependencies
├── README.md                  # Project documentation (this file)
├── .env.example               # Template environment configuration file
├── resumes/                   # Folder housing uploaded or sample resumes
├── jd/                        # Folder housing uploaded or sample Job Descriptions
├── output/                    # Exports of ranked candidate lists (CSV, JSON)
├── sample_data/               # Directory containing raw content for test files
├── screenshots/               # Application UI screenshots folder
└── utils/                     # Modular helper utilities
    ├── __init__.py
    ├── parser.py              # Resume and Job Description parsers
    ├── scorer.py              # Semantic and rule-based scoring module
    ├── ranker.py              # Score aggregator and CSV/JSON exporter
    ├── llm.py                 # Groq client wrapper and fallback generators
    ├── visualization.py       # Plotly dashboard chart renderers
    └── helpers.py             # File structure verifiers and sample generators
```

---

## Installation & Setup

### 1. Prerequisites
Ensure you have **Python 3.11+** installed on your operating system.

### 2. Create Virtual Environment
Open your terminal (PowerShell for Windows, Bash for macOS/Linux) and navigate to the project directory:

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries using pip:
```bash
pip install -r requirements.txt
```

### 4. API Key Configuration
Create a `.env` file in the root folder of the project. You can copy the template:
```bash
cp .env.example .env
```
Open the `.env` file and insert your actual Groq API Key:
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_goes_here
GROQ_MODEL=llama-3.3-70b-versatile
```

*Note: You can also override the API key directly in the Streamlit Sidebar interface during execution.*

---

## Run Instructions

Start the Streamlit application server:
```bash
streamlit run app.py
```

### Usage Steps:
1. **Load Sample Data (Recommended)**: Click the **🚀 Load 10 Sample Candidates & JD** button in the sidebar. This programmatically writes 10 realistic resumes and an AI developer JD directly onto your disk to demo the application's screening flow instantly.
2. **Upload Custom Files (Optional)**: Drop your own Job Description and multiple candidate resumes in PDF, DOCX, or TXT formats using the file drag-and-drop zones.
3. **Execute Analysis**: Click **🔍 Run Screening & Ranking Engine**. The system will parse text, run sentence embeds, rank profiles, call the Groq model, and display the results.
4. **Explore Results**:
   - **Leaderboard**: See the ranked candidate grid. Use download buttons to export the CSV or JSON file.
   - **Analytics**: Look at the interactive Plotly charts showing score groupings and distributions.
   - **Profile Explorer**: Inspect a candidate's custom recruiter report, summary, and missing skill badges.

---

## Design Trade-offs & Decisions

- **Local Sentence-Transformers vs. API Embeddings**: We use the local `all-MiniLM-L6-v2` transformer model for embedding generation. This ensures fast, free, and privacy-preserving candidate matching. We cache the model using Streamlit's resource cacher to avoid reload overheads.
- **Regex + Heuristics for Parsing**: Extracting structured entities like years of experience or degree levels from arbitrary resumes is difficult due to varying formats. We combined robust regex parsing with a fallback rule-based analyzer and LLM-assisted verification.
- **Fault-Tolerant LLM Integration**: API rate-limiting or network issues can block user workflows. To guarantee a production-grade experience, we implemented a complete rule-based fallback intelligence generator that mimics the Llama model output formatting when API keys are invalid or offline.

---

## Future Improvements

1. **Ollama Integration**: Allow screening teams to run local LLMs (like Llama-3-8B or Mistral) via Ollama, removing cloud API costs and keeping resume data entirely private.
2. **Named Entity Recognition (NER)**: Implement SpaCy models trained on resume entity classification to extract names, schools, and organizations with higher accuracy.
3. **Multi-Agent Debates**: Use LangChain or AutoGen to simulate a hiring committee (e.g., Technical Manager, HR Specialist, and Product Lead) debating a candidate's strengths before arriving at a recommendation.
4. **Historical Database Sync**: Add a database layer (SQLite/PostgreSQL) to store parsed resumes and historical evaluations to track applicant history across job openings.

---

## License
MIT License. Developed for automated recruitment workflows.
=======
# Ai-Resume-Screening-
AI-powered Resume Screening Agent that parses PDF/DOCX/TXT resumes, matches candidates against job descriptions using NLP semantic similarity (Sentence Transformers), ranks applicants with weighted scoring, generates recruiter insights using Groq LLM, and exports ranked CSV/JSON results.
>>>>>>> d6877e582825a31b2d1fe8a25e5a71965b532d8a
